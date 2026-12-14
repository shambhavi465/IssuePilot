import pytest

from ml.predict import load_artifacts, predict_all


@pytest.fixture(scope="module", autouse=True)
def artifacts():
    load_artifacts()


def test_predict_all_includes_similar_issues():
    result = predict_all(
        "App crashes when opening settings",
        "Clicking the settings gear icon causes a crash. Stack trace shows NullPointerException in config loader.",
    )

    assert "issue_type" in result
    assert "priority" in result
    assert "category" in result
    assert "similar_issues" in result
    assert isinstance(result["similar_issues"], list)
