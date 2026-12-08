import allure
import pytest

from ecg_interpreter.ecg.heart_rate_analyser import analyze_heart_rate
from ecg_interpreter.models.interpretation import Diagnosis


@pytest.mark.parametrize(
    ("heart_rate", "expected_diagnosis"),
    [
        pytest.param(0.0, Diagnosis.BRADYCARDIA, id="minimum-allowed-value"),
        pytest.param(59.9, Diagnosis.BRADYCARDIA, id="below-normal-boundary"),
        pytest.param(60.0, Diagnosis.NORMAL, id="lower-normal-boundary"),
        pytest.param(75.0, Diagnosis.NORMAL, id="inside-normal-range"),
        pytest.param(100.0, Diagnosis.NORMAL, id="upper-normal-boundary"),
        pytest.param(100.1, Diagnosis.TACHYCARDIA, id="above-normal-boundary"),
        pytest.param(300.0, Diagnosis.TACHYCARDIA, id="maximum-allowed-value"),
    ],
)
@allure.feature("Анализ ЧСС")
@allure.title("Классификация ЧСС: {heart_rate}")
def test_analyze_heart_rate_returns_expected_diagnosis(
    heart_rate, expected_diagnosis
):
    actual_diagnosis = analyze_heart_rate(heart_rate)

    assert actual_diagnosis == expected_diagnosis, (
        f"Для ЧСС {heart_rate} уд/мин ожидался диагноз "
        f"{expected_diagnosis.value!r}, получен {actual_diagnosis.value!r}"
    )


@pytest.mark.parametrize(
    ("heart_rate", "message"),
    [
        pytest.param(None, "Значение ЧСС не может быть пустыми", id="none"),
        pytest.param(-0.001, "Значение ЧСС не может быть отрицательным", id="below-zero"),
        pytest.param(300.001, "Значение ЧСС физиологически невозможно", id="above-maximum"),
        pytest.param(float("nan"), "Значение ЧСС должно быть конечным числом", id="nan"),
        pytest.param(float("inf"), "Значение ЧСС физиологически невозможно", id="positive-infinity"),
        pytest.param(float("-inf"), "Значение ЧСС не может быть отрицательным", id="negative-infinity"),
    ],
)
@allure.feature("Анализ ЧСС")
@allure.title("Ошибка при некорректной ЧСС: {heart_rate}")
def test_analyze_heart_rate_invalid_value_raises_error(heart_rate, message):
    with pytest.raises(ValueError) as error:
        analyze_heart_rate(heart_rate)
    assert message in str(error.value), f"Неожиданное сообщение: {error.value}"
