# ADR 0004 — Agent framework

- **Status:** Accepted · **Date:** 2026-05-31 · **Owner:** Puneeth

## Problem
The future Director/Writer/Cinematographer/Editor/Critic/Publisher agents (§36) need a framework. It must honor §30 (agents emit events to the orchestrator, never call each other directly), produce structured/validated outputs, and stay debuggable and deterministic enough for a retention-critical, anti-slop pipeline.

## Options considered
1. **Pydantic AI** — type-safe, Pydantic-v2-native agents.
2. **LangGraph** — graph-based durable agent execution with checkpointing.
3. **CrewAI** — role-playing "crew" multi-agent collaboration.
4. **OpenAI Agents SDK** — handoff-based multi-agent.
5. **Microsoft Agent Framework / AutoGen** — enterprise / legacy.

## Pros
- **Pydantic AI:** matches §2.2 Pydantic-v2 mandate; DI; structured outputs (scene plans, hook scores); built-in evals aligning with `packages/eval`; funded by Pydantic team.
- **LangGraph:** durable, resumable; checkpointer can persist to Postgres = one source of truth.
- **CrewAI:** persona→agent mapping is intuitive.

## Cons
- **CrewAI:** autonomous collaboration hides control; non-deterministic; fights §30 and the anti-slop bar.
- **OpenAI Agents SDK:** handoff model = agents calling agents (violates §30); pre-1.0 churn.
- **AutoGen:** officially maintenance-mode (dead) despite 58k stars; MAF is Azure-gravity (off-stack, conflicts §22).

## Final decision
**Pydantic AI as the default agent framework; LangGraph only where an agent needs durable, resumable multi-step internal reasoning (wire its checkpointer into Postgres). Reject CrewAI as the substrate and AutoGen entirely.**

## Justification
Pydantic AI is the cleanest architectural match for a Pydantic-v2 codebase and gives validated, evaluable outputs. Research flagged CrewAI's model as cosmetically appealing but structurally opposed to Aether's determinism, and AutoGen as a "stars ≠ health" trap.

## Risks
- Pydantic AI is young (1.x); LangGraph couples loosely to the LangChain org; agent layer could sprawl.

## Mitigations
- Keep agents as **stateless workers** that emit events; framework is an implementation detail behind a stable Pydantic DTO contract, so swapping is cheap. Add at least one eval test per agent (§30).
