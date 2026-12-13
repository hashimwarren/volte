![VOLTE](volte.webp)

# Personal AI Sovereignty

For the last two years, I've tried to stay on the frontier of getting work done with AI. Ironically, I've lost an incredible amount of time switching between AI tools and platforms.

I started with VS Code and GitHub Copilot, which gave me access to multiple models at a subsidized price. At the same time, I was using Claude at work. I split my coding, writing, and research between the two.

When GitHub Copilot changed its pricing and OpenAI started investing heavily in Codex, I decided to standardize on Codex.

That didn't last long.

Google's models suddenly got much better, and I was already paying for a Gemini subscription. At another job, I was required to use Claude. Meanwhile, Codex had fallen behind on some of the tasks I cared about.

Then OpenAI combined the Codex desktop experience with ChatGPT. Despite investing countless hours into making it work, I struggled to find my running tasks, understand what was running locally versus in the cloud, and distinguish my ChatGPT work from my Codex work.

I finally realized that **standardizing on a single model family and platform was a mistake.**

There will always be a better model around the corner. There will always be a reason to use a different harness. Pricing will change. Products will pivot. Employers will have their own requirements.

But every time I switched platforms, I left something behind. Memories. Workflows. Integrations. Internal apps. Hours of accumulated context about how I work.

The more productive I became with AI, the more expensive it became to leave.

## Intelligence should be interchangeable

I want the freedom to use the best intelligence available for any given task without having to rebuild my working environment every time a better model comes along.

I want my investment in AI to compound across generations of models, harnesses, and platforms.

That requires a different approach to building my personal AI infrastructure.

- **Model independence.** Use cloud and local models interchangeably, depending on the task, cost, performance, and privacy requirements.
- **Harness independence.** Use an agentic development environment that lets me switch between competing agents and run them side by side.
- **Portable integrations.** Keep my tools, MCP connections, and external services independent of any particular harness.
- **Persistent context.** Own my memories, instructions, workflows, and personal software so they remain useful across platforms.
- **Local-first computing.** Take full advantage of the hardware I already own and access it securely from anywhere.
- **Secure autonomy.** Give agents substantial freedom to do useful work while maintaining control over credentials, permissions, and access.

## The VOLTE Stack

After evaluating dozens of tools, I landed on a collection of technologies that work well together and allow me to maintain that independence.

- Varlock - [Environment Variables and Secrets Management](https://github.com/dmno-dev/varlock)
- Orca - [Agentic Development Environment](https://github.com/stablyai/orca)
- LM Studio - [Local AI Model Inference](https://lmstudio.ai/)
- Tailscale - [Private Mesh Network](https://github.com/tailscale/tailscale)
- Executor - [Tool Integrations for AI Agents](https://github.com/UsefulSoftwareCo/executor)

I favor open source software, local execution, fair pricing, well-funded companies, talented teams, rapid development, and maintainers who are receptive to feedback.

These are the tools that best meet my requirements today. I expect some of them to change.

In fact, the ability to replace any component of this stack is one of its most important features.
