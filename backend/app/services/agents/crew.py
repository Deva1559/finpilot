from crewai import Agent, Task, Crew, Process
from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings
import os

# Initialize Gemini LLM for CrewAI
def get_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-pro",
        google_api_key=settings.GEMINI_API_KEY if settings.GEMINI_API_KEY else os.environ.get("GEMINI_API_KEY", "mock-key")
    )

def create_financial_analyst_agent(llm):
    return Agent(
        role='Financial Analyst',
        goal='Analyze fundamental data, calculate key metrics like PE Ratio, ROE, ROCE, revenue growth, and interpret annual reports for {ticker}.',
        backstory='An expert quantitative analyst with a deep understanding of corporate finance, balance sheets, and earnings reports.',
        verbose=True,
        allow_delegation=False,
        llm=llm
    )

def create_news_analyst_agent(llm):
    return Agent(
        role='News Analyst',
        goal='Fetch recent news for {ticker}, analyze sentiment, and detect major market-moving events.',
        backstory='A seasoned financial journalist and market sentiment expert who can quickly gauge the impact of news on stock prices.',
        verbose=True,
        allow_delegation=False,
        llm=llm
    )

def create_risk_analyst_agent(llm):
    return Agent(
        role='Risk Analyst',
        goal='Calculate investment risk, detect red flags, and analyze debt exposure for {ticker}.',
        backstory='A cautious and meticulous risk manager whose job is to protect investors from unforeseen bankruptcies and high-debt traps.',
        verbose=True,
        allow_delegation=False,
        llm=llm
    )

def create_technical_analyst_agent(llm):
    return Agent(
        role='Technical Analyst',
        goal='Analyze price trends, moving averages, and identify support/resistance levels for {ticker}.',
        backstory='A chart-reading expert who relies on price action, volume, and technical indicators to time the market perfectly.',
        verbose=True,
        allow_delegation=False,
        llm=llm
    )

def create_investment_advisor_agent(llm):
    return Agent(
        role='Investment Advisor',
        goal='Combine all analytical reports for {ticker} and generate a final, easy-to-understand investment recommendation.',
        backstory='A fiduciary wealth manager who synthesizes complex data into clear, actionable advice for retail investors.',
        verbose=True,
        allow_delegation=True,
        llm=llm
    )

def run_stock_research_crew(ticker: str):
    llm = get_llm()
    
    financial_agent = create_financial_analyst_agent(llm)
    news_agent = create_news_analyst_agent(llm)
    risk_agent = create_risk_analyst_agent(llm)
    technical_agent = create_technical_analyst_agent(llm)
    advisor_agent = create_investment_advisor_agent(llm)
    
    task1 = Task(
        description=f'Extract and analyze the latest financial fundamentals and earnings data for {ticker}.',
        expected_output=f'A comprehensive summary of {ticker} fundamentals including revenue growth, profit margins, PE ratio, and ROE.',
        agent=financial_agent
    )
    
    task2 = Task(
        description=f'Find the latest news articles for {ticker} and provide a sentiment score (Positive/Neutral/Negative).',
        expected_output=f'A bulleted list of key news events for {ticker} with an overall sentiment score and impact prediction.',
        agent=news_agent
    )
    
    task3 = Task(
        description=f'Evaluate the debt-to-equity ratio and other risk factors for {ticker}. Identify any red flags.',
        expected_output=f'A risk assessment report for {ticker} highlighting potential vulnerabilities and debt exposure.',
        agent=risk_agent
    )
    
    task4 = Task(
        description=f'Analyze the recent price chart, 50-day and 200-day moving averages for {ticker}.',
        expected_output=f'A technical analysis report indicating whether {ticker} is in a bullish or bearish trend, with key support/resistance levels.',
        agent=technical_agent
    )
    
    task5 = Task(
        description=f'Review the fundamental, news, risk, and technical reports for {ticker}. Provide a final recommendation (Buy/Hold/Sell) and a health score (0-100).',
        expected_output=f'A final investment thesis for {ticker} formatted in Markdown, including a health score, grade (A to D), and actionable advice.',
        agent=advisor_agent
    )
    
    crew = Crew(
        agents=[financial_agent, news_agent, risk_agent, technical_agent, advisor_agent],
        tasks=[task1, task2, task3, task4, task5],
        process=Process.sequential,
        verbose=True
    )
    
    result = crew.kickoff(inputs={'ticker': ticker})
    return result
