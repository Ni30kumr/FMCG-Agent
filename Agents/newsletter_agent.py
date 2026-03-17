import asyncio
import pandas as pd
import os

from dotenv import load_dotenv
from autogen_agentchat.agents import AssistantAgent
from autogen_ext.models.openai import AzureOpenAIChatCompletionClient

from tools.pdf_tool import create_pdf

load_dotenv()


# -----------------------------
# Load Dataset
# -----------------------------

# df = pd.read_csv("data/credible_fmcg_deals.csv")

# articles = df[["title", "source", "date","text"]].to_dict(orient="records")


# -----------------------------
# Azure GPT-4o Client
# -----------------------------

model_client = AzureOpenAIChatCompletionClient(
    azure_deployment=os.getenv("AZURE_OPENAI_DEPLOYMENT"),
    model=os.getenv("AZURE_OPENAI_MODEL"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
)


# -----------------------------
# Agent Prompt
# -----------------------------

# -----------------------------
# Load Dataset
# -----------------------------

df = pd.read_csv("data/credible_fmcg_deals.csv")


# -----------------------------
# Agent Prompt
# -----------------------------

system_prompt = """
You are a market intelligence analyst.

Your job is to generate ONE newsletter section for ONE FMCG deal.

Return ONLY markdown.

Format:

## Deal: <Title>

Source:
Date:

Summary:
(3-4 sentences)

Strategic Insight:
(Why this deal matters in FMCG industry)
"""


assistant = AssistantAgent(
    name="deal_analyst",
    model_client=model_client,
    system_message=system_prompt
)


# -----------------------------
# Run Pipeline
# -----------------------------

async def main():

    newsletter_markdown = "# FMCG Deal Intelligence Newsletter\n\n"

    for i, row in df.iterrows():

        print("Processing:", row["title"])

        task = f"""
Generate a newsletter section for this FMCG deal.

Title: {row['title']}
Source: {row['source']}
Date: {row['date']}
Article: {row['text']}
"""

        result = await assistant.run(task=task)

        section = result.messages[-1].content

        newsletter_markdown += section + "\n\n"

    # Create PDF after all sections added
    pdf_result = create_pdf(newsletter_markdown)

    print(pdf_result)


asyncio.run(main())