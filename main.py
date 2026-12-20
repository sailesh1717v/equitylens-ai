from pathlib import Path
from ingestion.pdf_loader import load_pdf
from ingestion.text_chunker import chunk_pages
from ingestion.document_validator import detect_file_type,validate_financial_content
from ingestion.image_loader import load_image
from ingestion.metadata_extractor import detect_company, detect_financial_year
from storage.embedding_model import generate_embedding
from storage.vector_store import store_chunks, get_collection_count
from retrieval.hybrid_retriever import hybrid_search
from retrieval.reranker import rerank_documents
from generation.answer_generator import generate_answer
from ingestion.document_classifier import classify_document
from market_data.financial_data_service import fetch_company_financial_data
from analysis.financial_data_pipeline import process_financial_data
import pandas as pd
from intelligence.company_profile import build_company_profile
from intelligence.business_research_service import research_company_business
from intelligence.company_comparison_service import compare_company_group

def run_document_research():
    file_path = input("Enter the PDF or image file path: ").strip()
    if not file_path:
        print("A file path is required.")
        return

    validation = detect_file_type(file_path)

    if validation["status"] == "rejected":
        print(f"File rejected: {validation['reason']}")
        return

    if validation["file_type"] == "image":
        print("Image detected. Starting OCR processing...")
        pages = load_image(file_path)
    elif validation["file_type"] == "pdf":
        print("PDF detected. Extracting text (with OCR fallback for scanned pages)...")
        pages = load_pdf(file_path)
    else:
        print("Unsupported file type.")
        return

    if not pages:
        raise ValueError("No readable text found in the document.")

    content_validation = validate_financial_content(pages)
    if content_validation["status"] == "rejected":
        print(f"Document rejected: {content_validation['reason']}")
        return
    print(f"Content validation: {content_validation['reason']}")
    print(f"Matched groups: {content_validation['matched_groups']}")

    print(f"Pages extracted: {len(pages)}")

    document_type = classify_document(pages)
    print(f"Document Type: {document_type}")

    company = detect_company(pages)
    financial_year = detect_financial_year(pages)

    if not company:
        company = input("Enter the company name: ").strip()
    if not financial_year:
        financial_year = input("Enter the financial year (e.g. FY2025): ").strip()
    if not company or not financial_year:
        raise ValueError("Company name and financial year are required.")

    print("\nDocument Information:")
    print(f"Company: {company}")
    print(f"Financial Year: {financial_year}")
    print(f"Document Type: {document_type}")

    chunks = chunk_pages(
        pages,
        company=company,
        financial_year=financial_year,
        document_name=Path(file_path).name,
        document_type=document_type,
    )
    print(f"Chunks created: {len(chunks)}")

    embeddings = [
        generate_embedding(chunk["text"]).tolist()
        for chunk in chunks
    ]
    print(f"Embeddings generated: {len(embeddings)}")

    store_chunks(chunks, embeddings)
    print(f"Total records in ChromaDB: {get_collection_count()}")

    query = input("\nAsk a question about the document: ").strip()

    if not query:
        print("Search query cannot be empty.")
        return

    results = hybrid_search(
        query,
        top_k=10,
        candidate_k=10,
        company=company,
        financial_year=financial_year
    )

    if not results:
        print("\nNo relevant information found.")
        return

    reranked_results = rerank_documents(
        query,
        results,
        top_k=5
    )
    print("\nDEBUG: RETRIEVED EVIDENCE")
    for index,result in enumerate(reranked_results,start=1):
        metadata=result["metadata"]
        print(f"\nSource {index}")
        print(f"Document: {metadata['document_name']}")
        print(f"Page: {metadata['page_number']}")
        print(f"Text:\n{result['text']}")

    if not reranked_results:
        print("\nNo relevant information found after reranking.")
        return

    print("\nGenerating AI answer...\n")

    answer = generate_answer(query, reranked_results)

    print("=" * 60)
    print("EQUITYLENS AI - FINANCIAL RESEARCH ANSWER")
    print("=" * 60)
    print(answer)
    print("=" * 60)

def run_financial_research():
    symbol = input("Enter stock symbol (e.g. INFY.NS): ").strip()

    if not symbol:
        print("Stock symbol is required.")
        return

    frequency = input("Choose frequency (annual/quarterly): ").strip().lower()

    if frequency not in ("annual", "quarterly"):
        print("Invalid frequency.")
        return

    try:
        print("\nFetching company financial data...")

        data = fetch_company_financial_data(
            symbol,
            frequency=frequency,
            historical_period="1y",
        )
        data = process_financial_data(data)
        company_profile = build_company_profile(
            data,
            data
        )

        print("\n" + "=" * 60)
        print("EQUITYLENS AI - COMPANY FINANCIAL RESEARCH")
        print("=" * 60)

        print("\nCOMPANY PROFILE")
        for key, value in data["profile"].items():
            print(f"{key}: {value}")

        print("\nRECENT STOCK PRICES")
        print(data["historical_data"].tail().to_string())

        for statement_type, statement in (
            data["financial_statements"].items()
        ):
            print(f"\n{statement_type.upper()} STATEMENT")
            print(statement.head(10).to_string(index=False))

        growth = data.get("growth_analysis")

        print("\nGROWTH ANALYSIS")
        print("=" * 60)

        
        if growth is not None and not growth.empty:
            display_growth = growth.copy()

            for column in ["yoy_growth_pct", "qoq_growth_pct"]:
                display_growth[column] = display_growth[column].apply(
                    lambda value: f"{value:.2f}%" if pd.notna(value) else "N/A"
                )

            print(
                display_growth[
                    [
                        "metric",
                        "reporting_period",
                        "frequency",
                        "yoy_growth_pct",
                        "qoq_growth_pct",
                    ]
                ].to_string(index=False)
            )
        else:
            print("Growth analysis is unavailable.")
        
        health = data.get("financial_health_analysis")
        print("\nFINANCIAL HEALTH ANALYSIS")
        print("=" * 60)

        if health is not None and not health.empty:
            display_health = health.copy()
            percentage_columns = ["roe_pct", "roce_pct"]
            ratio_columns = [
                "debt_to_equity",
                "current_ratio",
                "quick_ratio",
            ]

            for column in percentage_columns:
                display_health[column] = display_health[column].apply(
                    lambda value: f"{value:.2f}%"
                    if pd.notna(value) else "N/A"
                )

            for column in ratio_columns:
                display_health[column] = display_health[column].apply(
                    lambda value: f"{value:.2f}"
                    if pd.notna(value) else "N/A"
                )

            print(
                display_health.to_string(index=False)
            )
        else:
            print("Financial health analysis is unavailable.")


        cash_flow = data.get("cash_flow_analysis")

        print("\nCASH FLOW ANALYSIS")
        print("=" * 60)

        if cash_flow is not None and not cash_flow.empty:
            display_cash_flow = cash_flow.copy()

            numeric_columns = [
                "operating_cash_flow",
                "capital_expenditure",
                "free_cash_flow",
                "net_income",
            ]

            for column in numeric_columns:
                display_cash_flow[column] = display_cash_flow[column].apply(
                    lambda value: f"{value:,.2f}" if pd.notna(value) else "N/A"
                )

            display_cash_flow["cash_conversion_ratio"] = (
                display_cash_flow["cash_conversion_ratio"].apply(
                    lambda value: f"{value:.2f}x" if pd.notna(value) else "N/A"
                )
            )

            print(display_cash_flow.to_string(index=False))

        else:
            print("Cash flow analysis is unavailable.")


        financial_score = data.get("financial_score")

        print("\nFINANCIAL PERFORMANCE SCORE")
        print("=" * 60)

        if financial_score is not None:
            print(
                f"Overall Score: "
                f"{financial_score['overall_score']}/100"
            )

            print(
                f"Data Coverage: "
                f"{financial_score['data_coverage_pct']}%"
            )

            print("\nCategory Scores:")

            for category, score in financial_score["category_scores"].items():
                if score is not None:
                    print(f"{category.replace('_', ' ').title()}: {score}/100")
                else:
                    print(f"{category.replace('_', ' ').title()}: N/A")

            print("\nStrengths:")
            if financial_score["strengths"]:
                for strength in financial_score["strengths"]:
                    print(f"- {strength}")
            else:
                print("- No strong categories identified.")

            print("\nWeaknesses:")
            if financial_score["weaknesses"]:
                for weakness in financial_score["weaknesses"]:
                    print(f"- {weakness}")
            else:
                print("- No weak categories identified.")

            print("\nScoring Note:")
            print(financial_score["scoring_note"])


            interpretation = data.get("financial_score_interpretation")

            print("\nFINANCIAL SCORE INTERPRETATION")
            print("=" * 60)

            if interpretation is not None:
                print(f"Classification: {interpretation['classification']}")
                print(interpretation["summary"])

                print(
                    f"Coverage Assessment: "
                    f"{interpretation['coverage_assessment']}"
                )

                if interpretation["coverage_warning"]:
                    print(
                        f"Warning: "
                        f"{interpretation['coverage_warning']}"
                    )

                print("\nLimitations:")
                print(interpretation["limitations"])

            else:
                print("Financial score interpretation is unavailable.")


        else:
            print("Financial performance scoring is unavailable.")

        print("\nCOMPANY INTELLIGENCE PROFILE")
        print("=" * 60)

        company_info = company_profile["company_information"]

        print(f"Company: {company_info['name']}")
        print(f"Symbol: {company_info['symbol']}")
        print(f"Sector: {company_info['sector']}")
        print(f"Industry: {company_info['industry']}")
        print(f"Country: {company_info['country']}")

        print("\nProfile generated successfully.")

        print("\nBUSINESS INTELLIGENCE RESEARCH")
        print("=" * 60)

        company_name = company_info.get("name")

        search_company = input(
            f"Company name in uploaded documents [{company_name}]: "
        ).strip()

        if not search_company:
            search_company = company_name

        financial_year = input(
            "Financial year to search (e.g. FY2025, press Enter for all years): "
        ).strip()

        if not financial_year:
            financial_year = None

        try:
            print("\nResearching company business information...")

            business_result = research_company_business(
                company=search_company,
                financial_year=financial_year,
                top_k=5,
            )

            if business_result["status"] == "success":

                business = business_result["business_intelligence"]

                print("\nBUSINESS OVERVIEW")
                print(business["business_overview"] or "Not available.")

                sections = [
                    ("PRODUCTS AND SERVICES", "products_services"),
                    ("BUSINESS SEGMENTS", "business_segments"),
                    ("COMPETITIVE ADVANTAGES", "competitive_advantages"),
                    ("BUSINESS RISKS", "business_risks"),
                    ("REVENUE SOURCES", "revenue_sources"),
                ]

                for heading, key in sections:
                    print(f"\n{heading}")

                    values = business[key]

                    if values:
                        for item in values:
                            print(f"- {item}")
                    else:
                        print("Not available in retrieved documents.")

                validation = business_result["evidence_validation"]

                print("\nEVIDENCE VALIDATION")
                print(f"Verified quotations: {validation['verified_count']}")
                print(f"Rejected quotations: {validation['rejected_count']}")

                print("\nSOURCES")

                for source in business_result["sources"]:
                    print(
                        f"- {source['document_name']}, "
                        f"Page {source['page_number']}"
                    )

            else:
                print(
                    "\nBusiness intelligence unavailable: "
                    + business_result.get(
                        "message",
                        "Insufficient document evidence."
                    )
                )

        except Exception as error:
            print(f"\nBusiness intelligence research failed: {error}")

        print("\nCompany research completed.")

    except Exception as error:
        print(f"\nFinancial research failed: {error}")


def run_company_comparison():
    print("\n=== EquityLens AI: Company Comparison ===")

    target_symbol = input(
        "Enter target company symbol (e.g. INFY.NS): "
    ).strip().upper()

    competitor_input = input(
        "Enter competitor symbols separated by commas (e.g. TCS.NS,WIPRO.NS): "
    ).strip().upper()

    if not target_symbol or not competitor_input:
        print("Target company and competitors are required.")
        return

    competitor_symbols = [
        symbol.strip()
        for symbol in competitor_input.split(",")
        if symbol.strip()
    ]

    if target_symbol in competitor_symbols:
        competitor_symbols.remove(target_symbol)

    if not competitor_symbols:
        print("Please enter at least one competitor.")
        return

    try:
        print("\nResearching companies. This may take some time...\n")

        report = compare_company_group(
            target_symbol=target_symbol,
            competitor_symbols=competitor_symbols,
            frequency="annual",
        )

        print("\n=== COMPETITIVE INTELLIGENCE REPORT ===")

        print("\nTarget Company:")
        print(report.get("target_company", {}).get(
            "company_information", {}
        ).get("name", target_symbol))

        print("\nCompetitors:")
        for competitor in report.get("competitors", []):
            company_info = competitor.get("company_information", {})
            print(
                f"- {company_info.get('name', 'Unknown')} "
                f"({company_info.get('symbol', 'N/A')})"
            )

        print(report.get("formatted_report", "Report formatting unavailable."))

        print("\n=== DISCLAIMER ===")
        print(report.get("disclaimer", ""))

        print("\nCompany comparison completed.")

    except Exception as e:
        print(f"\nCompany comparison failed: {e}")


def main():
    while True:
        print("\n===== EquityLens AI =====")
        print("1. Document Research")
        print("2. Company Financial Research")
        print("3. Company Comparison")
        print("4. Exit")

        choice = input("Select an option: ").strip()

        if choice == "1":
            run_document_research()
        elif choice == "2":
            run_financial_research()
        elif choice == "3":
            run_company_comparison()
        elif choice == "4":
            print("Exiting EquityLens AI.")
            break
        else:
           print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
