
# Import the required libraries
import os
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
from dotenv import load_dotenv

load_dotenv()


# OpenRouter Model Setup
model_open_router = ChatOpenAI(
    model="openrouter/free",
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)


# Gemini Model Setup
model_gemini = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"),
    temperature=0.3,
)


# 1st Agent - Web Search Agent
def build_search_agent():
    return create_agent(
        model=model_open_router,
        tools=[web_search]
    )


# 2nd Agent - Web Scraping Agent
def build_reader_agent():
    return create_agent(
        model=model_gemini,
        tools=[scrape_url]
    )


# Writer chain 

writer_prompt = ChatPromptTemplate.from_messages([
    ('system', 'You are an expert research writer. Write clear, structured and insightful reports.'),
    ('human', """ Write a detailed research report on the topic below

Topic: {topic}

Research Gathered: 
{research}

Structured report as:
- Introduction
- Key Findings ( minimun 3 well-explained points )
- Conclusion
- Sources ( list all URLs found in the research )

Be detailed, factual and professional.""")
])


writer_chain = writer_prompt | model_gemini | StrOutputParser()


# Critic chain 

critic_prompt = ChatPromptTemplate.from_messages([
    ('system', 'You are a sharp and constructive research critic. Be honest and specific.'),
    ('human', """ Review the research report below and evaluate it strictly.

Report: 
{report}

Respond in the exact format: 

Score: X/10

Strengths: 
-...
-...

Areas to Improve: 
-...
-...

One line verdict: """)
])

critic_chain = critic_prompt | model_gemini | StrOutputParser()