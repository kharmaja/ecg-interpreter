import allure
import pytest

from ecg_interpreter.ecg.risk_analyser import risk_score
from ecg_interpreter.models.ecg_data import STSegment


@pytest.mark.parametrize(
    ("reading_kwargs", "expected"),
    [
        pytest.param({"heart_rate": 75.0}, 0.0, id="normal"),
        pytest.param({"heart_rate": 59.9}, 6.0, id="bradycardia"),
        pytest.param({"heart_rate": 100.1}, 6.0, id="tachycardia"),
        pytest.param(
            {"heart_rate": 75.0, "st_segment": STSegment.ELEVATION, "q_wave": True},
            0.0,
            id="infarction-normal-heart-rate",
        ),
        pytest.param(
            {"heart_rate": 100.1, "st_segment": STSegment.ELEVATION, "q_wave": True},
            32.0,
            id="infarction-tachycardia",
        ),
    ],
)
@allure.feature("Показатель риска")
@allure.title("Расчёт риска по текущей формуле: {reading_kwargs}")
def test_risk_score_returns_value_using_current_formula(ecg_data_factory, reading_kwargs, expected):
    reading = ecg_data_factory(**reading_kwargs)

    assert risk_score(reading) == pytest.approx(expected), (
        f"Для измерения {reading_kwargs} ожидался риск {expected}"
    )


@allure.feature("Показатель риска")
@allure.title("Ошибка при отсутствии данных ЭКГ")
def test_risk_score_none_data_raises_error():
    with pytest.raises(ValueError) as error:
        risk_score(None)
    assert "Данные ЭКГ не могут быть пустыми" in str(error.value), (
        f"Неожиданное сообщение: {error.value}"
    )


@pytest.mark.parametrize(
    ("heart_rate", "message"),
    [
        pytest.param(None, "Значение ЧСС не может быть пустыми", id="none"),
        pytest.param(-1.0, "Значение ЧСС не может быть отрицательным", id="negative"),
        pytest.param(
            300.001,
            "Значение ЧСС физиологически невозможно",
            id="above-maximum",
        ),
        pytest.param(float("nan"), "Значение ЧСС должно быть конечным числом", id="nan"),
        pytest.param(float("inf"), "Значение ЧСС физиологически невозможно", id="inf"),
        pytest.param(
            float("-inf"),
            "Значение ЧСС не может быть отрицательным",
            id="negative-inf",
        ),
    ],
)
@allure.feature("Показатель риска")
@allure.title("Ошибка при некорректной ЧСС: {heart_rate}")
def test_risk_score_invalid_heart_rate_raises_error(
    ecg_data_factory, heart_rate, message
):
    reading = ecg_data_factory(heart_rate=heart_rate)

    with pytest.raises(ValueError) as error:
        risk_score(reading)
    assert message in str(error.value), f"Неожиданное сообщение: {error.value}"


@allure.feature("Показатель риска")
@allure.title("Проверка ЧСС при элевации ST")
def test_risk_score_validates_heart_rate_even_with_st_elevation(ecg_data_factory):
    reading = ecg_data_factory(
        heart_rate=-1.0,
        st_segment=STSegment.ELEVATION,
        q_wave=True,
    )

    with pytest.raises(ValueError) as error:
        risk_score(reading)
    assert "Значение ЧСС не может быть отрицательным" in str(error.value), (
        f"Неожиданное сообщение: {error.value}"
    )
