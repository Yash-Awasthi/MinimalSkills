# ai-products

Load when the product or feature depends on a language model or other AI capability: deciding to build, defining success, economics, risk, and roadmapping when capabilities change quickly.

## should this be an AI feature

Use AI where the task is fuzzy, language-heavy or high-variance, where a good-but-imperfect answer is valuable, where a human can check or edit the result cheaply, and where deterministic code would be brittle. Avoid it where exact correctness is mandatory and unverifiable, where a simple rule or lookup works, where a wrong answer is catastrophic and irreversible without review, or where regulation requires explainable decisions you cannot provide. A feature is not better because it contains a model; it is better if the job gets done more reliably or cheaply.

Check first whether the incumbent workaround is "ask a general assistant". If users can do the job in a general chat tool, your advantage must be context, data, workflow integration, trust or distribution, not the model itself.

## define success as evals

Acceptance criteria for AI features are measured on an evaluation set built from real inputs, not demos (ai-agents-orchestration/references/evals.md). Define up front: the task success rate that makes it worth shipping, the error types that are unacceptable (zero-tolerance categories), latency and cost per task budgets, and the human-review rate you can afford. Report metric, n and interval. Include adversarial and ugly inputs. Track production quality with sampled review and user feedback, and add new failures to the eval set.

## the user experience of uncertainty

Design for imperfect outputs: show sources and let users verify, make editing and undo easy, expose confidence honestly (not decoration), default to suggestions rather than irreversible actions, keep a human in the loop where stakes are high, and provide a clear path to a human or a manual alternative. Communicate limits plainly. Measure acceptance, edit distance and abandonment, not only usage.

## economics

Compute cost per completed task, including retries, tool calls, retrieval, long context, evaluation and human review, using measured tokens rather than assumptions. Gross margin must survive heavy users: a flat-rate plan with unbounded usage is a risk. Options: usage-based pricing, credits, rate limits, tiered models (small model for easy cases, escalation for hard ones, validated on evals), caching, batching. Re-run the numbers as model prices and capabilities change. Epoch AI reports that the price of reaching a fixed benchmark level has fallen by between 9x and 900x per year depending on the milestone (about 40x per year for GPT-4-level PhD-science questions in its March 2025 analysis), and a later Epoch analysis puts the average decline near 13x per year, from roughly 75x per year for just-debuted state-of-the-art performance to about 4.7x per year two years later; a separate study finds 5x to 10x per year for frontier-level performance. Three caveats: these are prices per token at a fixed benchmark score, not the cost of your task (reasoning models can spend far more tokens per task); the newest frontier capability is not cheap at launch, it becomes cheap with a lag; and benchmark scores may not track your use case. Plan for fixed-capability costs to fall and for frontier-capability costs to stay high.

Flat-rate pricing is where usage skew bites. In a simulation with illustrative inputs ($20 per month, $0.02 per task, tasks per month lognormal with a median of 300), 19.7% of users cost more than they paid, the top 5% of users generated 41% of the cost, and the blended gross margin was 18.6%. A fair-use cap at 800 tasks lifted the blended margin to 61.2%; overage at $0.04 per task above 800 gave 56.1% with no user left unprofitable. Measure your own usage distribution before choosing a plan, because the mean hides the tail.

## roadmapping under fast capability change

Model capabilities improve every few months. Planning has to expect it:

- Prefer thin scaffolding that can be deleted when models improve over elaborate workarounds that encode today's weaknesses. Separate durable assets (data, workflow integration, evals, UX, distribution, trust) from perishable ones (prompt hacks, brittle pipelines).
- Keep an eval suite as the way to adopt new models quickly and safely; switching cost should be days.
- Treat "wait for the next model" as a real option for features blocked by capability, and note the trigger that would reopen them (a measured threshold on your evals).
- Avoid single-vendor lock-in where practical: abstract the provider boundary, keep prompts and tools portable, and track alternatives.
- Re-evaluate build versus buy periodically; what needed a custom pipeline may now be a prompt.
- Capability can also create competitors: ask what happens to your value if a general product adds this feature.

## risk and governance

| risk | consider |
| --- | --- |
| quality and hallucination | evals, grounding in sources, review for high-stakes use |
| security and prompt injection | the agent's permissions and data access (ai-agents-orchestration/references/ai-sec.md) |
| privacy and data use | what data goes to which provider, retention, training use, tenant isolation, consent |
| legal and IP | licensing of training and retrieval data, output ownership, regulated domains, jurisdictions |
| bias and fairness | evaluate across segments; document limits |
| reliability and dependency | provider outages, rate limits, version deprecations, fallback behavior |
| reputational | harmful or embarrassing outputs; red-team before launch |
| regulation | requirements by region and use case (for example transparency, risk classification); consult counsel |

Document intended use, limits and monitoring. Have an incident process for AI failures: how to detect, disable a feature quickly (kill switch), communicate and fix.

## metrics that matter

Task success and quality (from evals and sampled review), time saved or outcome improved for users, adoption and retention of the AI feature, cost per task and gross margin, escalation or human-review rate, safety incidents, latency percentiles, user trust signals (feedback, edits, reversals). Beware vanity metrics like number of prompts or generations.

## go-to-market notes

Lead with the job done and proof (case studies with real numbers) rather than the technology. Offer safe trials and clear data handling terms for buyers. Enterprise buyers ask about security, data residency, auditability and admin controls early; prepare answers. Be precise about what the product can and cannot do; overclaiming damages trust faster in AI than elsewhere.

## sources

- Epoch AI, "LLM inference prices have fallen rapidly but unequally across tasks" (March 2025) and "The plunging price of thought"; "The Price of Progress" (arXiv 2511.23455). Prices per token at fixed benchmark performance, with the caveats on reasoning-token use and benchmark gaming noted above.
- The flat-rate margin figures are a simulation with stated, illustrative inputs, not market data.
