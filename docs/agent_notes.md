## 5. One agent or several (6 to 10 lines)

For Swiggy Care Copilot, I selected a single-agent architecture because the project has only four tools and follows one clear workflow.
A single agent can coordinate ticket triage, order information retrieval, refund-risk assessment and policy-based responses.
This architecture is easier to implement, test, debug and monitor through execution traces.
Using multiple agents at this stage could introduce unnecessary communication and coordination overhead.
However, a multi-agent architecture may become useful when the system has more tools, separate development teams or different access permissions.
For example, a triage agent could identify the complaint category and extract the order ID.
An order agent could retrieve delivery details, assess refund risk and check credit information.
A policy agent could retrieve relevant company rules and provide policy-supported explanations.
The agents would need to exchange information such as the order ID, complaint category and tool results to complete the workflow.
Therefore, a single agent is the more practical choice for the current project, while a multi-agent architecture could support future expansion.
