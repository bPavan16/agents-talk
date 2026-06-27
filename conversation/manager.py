from collections.abc import Callable
from datetime import datetime

from agents.config import AppConfig
from agents.registry import AgentRegistry
from conversation.logger import ConversationLogger
from conversation.models import ConversationState, Message
from storage.db import Storage

OnRoundStart = Callable[[int, int], None]
OnMessage = Callable[[Message], None]


class ConversationManager:
    def __init__(self, config: AppConfig):
        self._config = config
        self._registry = AgentRegistry(config)
        self._logger = ConversationLogger()
        self._storage = Storage()

    def run(
        self,
        topic: str,
        on_round_start: OnRoundStart | None = None,
        on_message: OnMessage | None = None,
    ) -> ConversationState:
        state = ConversationState(
            topic=topic,
            total_rounds=self._config.discussion_rounds,
        )
        discussion_agents = self._registry.discussion_agents()
        agent_names = [a.name for a in discussion_agents]
        self._logger.log_discussion_start(topic, agent_names, state.total_rounds)

        for round_num in range(1, state.total_rounds + 1):
            state.current_round = round_num
            self._logger.log_round_start(round_num, state.total_rounds)
            if on_round_start:
                on_round_start(round_num, state.total_rounds)

            for agent in discussion_agents:
                try:
                    response = agent.respond(topic, state.history_as_dicts())
                    message = Message(
                        sender=agent.name,
                        content=response.content,
                        provider=response.provider,
                        model=response.model,
                        prompt_tokens=response.prompt_tokens,
                        completion_tokens=response.completion_tokens,
                        total_tokens=response.total_tokens,
                        latency=response.latency,
                        round_number=round_num,
                    )
                    state.add_message(message)
                    self._logger.log_message(message)
                    if on_message:
                        on_message(message)
                except Exception as exc:
                    self._logger.log_error(agent.name, exc)

        self._logger.log_moderator_start()
        try:
            moderator = self._registry.moderator()
            mod_response = moderator.synthesize(topic, state.history_as_dicts())
            state.final_report = mod_response.content
            mod_message = Message(
                sender="moderator",
                content=mod_response.content,
                provider=mod_response.provider,
                model=mod_response.model,
                prompt_tokens=mod_response.prompt_tokens,
                completion_tokens=mod_response.completion_tokens,
                total_tokens=mod_response.total_tokens,
                latency=mod_response.latency,
                round_number=0,
            )
            state.add_message(mod_message)
            self._logger.log_message(mod_message)
            if on_message:
                on_message(mod_message)
        except Exception as exc:
            self._logger.log_error("moderator", exc)

        state.end_time = datetime.utcnow()
        self._logger.log_discussion_end(state)
        conv_id = self._storage.save(state)
        state._conv_id = conv_id  # type: ignore[attr-defined]
        return state
