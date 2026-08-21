"""
main.py
-------
Entry point. Run this with "python main.py".

Starts a simple chat loop: you type a question, the agent answers.
Conversation memory only lasts for this one run -- closing the chat
forgets it.
"""

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage

from agent import build_agent

load_dotenv()  # reads .env into environment variables


def main():
    print("TRS-Agent fraud insights chat.")
    print("Ask about procurement, pension, or paper fraud. Type 'exit' or 'quit' to leave.\n")

    agent = build_agent()
    messages = []  # the running conversation for this session only

    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            break

        if question.lower() in ("exit", "quit"):
            print("Bye!")
            break
        if not question:
            continue

        messages.append(HumanMessage(content=question))

        try:
            result = agent.invoke({"messages": messages})
        except Exception as error:
            print(f"[error] Something went wrong talking to the LLM: {error}\n")
            messages.pop()  # drop the question so a failed turn doesn't poison the next one
            continue

        # result["messages"] is the full conversation so far, including the
        # agent's new reply -- just keep using it as our running history.
        messages = result["messages"]
        answer = messages[-1].content
        print(f"Agent: {answer}\n")


if __name__ == "__main__":
    main()
