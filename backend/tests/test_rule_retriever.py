from app.services.rule_retriever import RuleRetriever


def test_retriever_returns_relevant_language_and_security_rules():
    retriever = RuleRetriever.from_documents(
        {
            "python.md": "Python security: avoid eval and exec. Validate user input.",
            "logging.md": "Logging rules: use structured logs and avoid sensitive data.",
            "java.md": "Java rules: prefer immutable value objects.",
        }
    )

    results = retriever.retrieve(
        language="python",
        diff_text='+eval(user_input)\n+logger.info("password=%s", password)',
        top_k=2,
    )

    assert len(results) == 2
    assert results[0].source == "python.md"
    assert "eval" in results[0].content
    assert any(result.source == "logging.md" for result in results)
