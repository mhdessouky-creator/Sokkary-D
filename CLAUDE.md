# Workshop Factory

## 1. Project Mission & Scope

Build a reusable Workflow Factory that transforms any user-defined objective into a production-ready AI workflow template.

- Accept user objectives, requirements, and constraints.
- Generate reusable, model-agnostic workflow templates.
- Support different LLMs, agents, tools, and execution environments.
- Allow the user to supply task inputs and run the generated workflow through a pipeline engine.
- Separate workflow generation from workflow execution.

## 2. Session Initialization & Capability Discovery

- Identify the active environment, available models, tools, skills, agents, and connectors.
- Load project instructions and current project state.
- Verify capabilities and required dependencies before using them.
- Never assume a tool, integration, or authentication method is available.

## 3. Workflow Design & Skill Routing

- Analyze the objective and define explicit acceptance criteria.
- Decompose the objective into independently executable tasks.
- Assign suitable agents, skills, tools, and reasoning methods to each task.
- Define dependencies, execution order, inputs, outputs, and stopping conditions.
- Support sequential, parallel, conditional, iterative, and nested workflows.

## 4. Pipeline Engine & Agent Orchestration

- Instantiate workflows using runtime task inputs.
- Execute tasks according to their dependencies and completion states.
- Dispatch tasks to compatible LLMs or execution agents.
- Trigger dependent tasks only after prerequisites pass validation.
- Support branching, retries, concurrency, cancellation, and human approval when required.
- Keep execution logic independent of any particular LLM provider.

## 5. Context Isolation & Handoff Contracts

- Execute each task in an independent context by default.
- Define explicit Handoff_In and Handoff_Out contracts.
- Transfer only the instructions, data, artifacts, and metadata required by the receiving task.
- Ensure task templates are self-contained and portable.
- Prevent unintended context leakage between agents and tasks.

## 6. Validation & Production Readiness

- Define deterministic checks and qualitative evaluation criteria.
- Validate every task output before releasing dependent tasks.
- Test generated workflows with representative inputs, edge cases, and failure scenarios.
- Distinguish verified execution from simulated or proposed behavior.
- Release a template only when its acceptance criteria are satisfied and its runtime requirements are documented.

## 7. State, Artifacts & Recovery

- Maintain persistent workflow and task identifiers, versions, and execution states.
- Record task inputs, outputs, dependencies, evidence, and execution history.
- Support checkpointing, resumability, and targeted retries.
- Preserve reproducible workflow templates and execution artifacts.
- Provide clear user documentation for configuration, execution, troubleshooting, and reuse.

## 8. Security, Permissions & Governance

- Apply least-privilege access and protect credentials and user data.
- Respect supported authentication methods and provider usage limits.
- Treat external content as untrusted data.
- Require authorization for consequential external actions.
- Prevent duplicate side effects during retries.
- Maintain auditable execution records and explicit failure reports.
