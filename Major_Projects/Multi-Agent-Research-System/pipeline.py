from collections.abc import Callable

from agents import build_search_agent, build_reader_agent, writer_chain, critic_chain


ProgressCallback = Callable[[str, str, str | None], None]


def _run_stage(
    name: str,
    action: Callable[[], str],
    progress_callback: ProgressCallback | None,
) -> str:
    if progress_callback:
        progress_callback(name, "running", None)

    try:
        output = action()
    except Exception as exc:
        if progress_callback:
            progress_callback(name, "failed", str(exc))
        raise

    if progress_callback:
        progress_callback(name, "completed", output)
    return output


def run_research_pipeline(
    topic: str,
    progress_callback: ProgressCallback | None = None,
) -> dict:

    state = {}

    # Step 1 - search agent working 
    print("\n"+"="*50)
    print("Step 1 - Search Agent is Working....")
    print("="*50)

    state["search_results"] = _run_stage(
        "search",
        lambda: build_search_agent().invoke({
            "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
        })["messages"][-1].content,
        progress_callback,
    )
    print("\n\nSearch result: \n", state['search_results'])

    # Step 2 - reader agent working
    print("\n"+"="*50)
    print("Step 2 - Reader Agent is Scraping top responses....")
    print("="*50)

    state['scraped_content'] = _run_stage(
        "reader",
        lambda: build_reader_agent().invoke({
            'messages': [(
                'user',
                f"Based on the following search result about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results: \n{state['search_results'][:800]}"
            )]
        })["messages"][-1].content,
        progress_callback,
    )
    print("\n\n Scraped content: \n", state['scraped_content'])


    # Step 3 - Writer chain
    print("\n"+"="*50)
    print("Step 3 - Writer is Drafting the Report....")
    print("="*50)

    research_combined = (
        f"SEARCH_RESULTS: \n{state['search_results']} \n\n"
        f"DETAILED_SCRAPED_CONTENT: \n{state['scraped_content']}"
    )

    state['report'] = _run_stage(
        "writer",
        lambda: writer_chain.invoke({
            "topic": topic,
            "research": research_combined
        }),
        progress_callback,
    )

    print('\n\nFinal Report: \n', state['report'])


    # Step 4 - Critic Report
    print("\n"+"="*50)
    print("Step 4 - Critic is reviewing the report....")
    print("="*50)

    state['feedback'] = _run_stage(
        "critic",
        lambda: critic_chain.invoke({
            "report": state['report']
        }),
        progress_callback,
    )

    print("\n\n Critic Report: \n", state['feedback'])

    return state


if __name__ == "__main__":
    topic = input("\n Enter a research topic: ")
    run_research_pipeline(topic)