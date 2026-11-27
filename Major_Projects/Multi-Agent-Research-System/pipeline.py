from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain


def run_research_pipeline(topic: str) -> dict:

    state = {}

    # Step 1 - search agent working 
    print("\n"+"="*50)
    print("Step 1 - Search Agent is Working....")
    print("="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
    })

    state["search_results"] = search_result['messages'][-1].content
    print("\nSearch result: ", state['search_results'])

    # Step 2 - reader agent working
    print("\n"+"="*50)
    print("Step  - Reader Agent is Scraping top responses....")
    print("="*50)

    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        'message': [(
            'User', 
            f"Based on the following search result about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results: \n{state['search_results'][:800]}"
        )]
    })