import allure
import pytest

from ecg_interpreter.ecg.interpreter import interpret_ecg
from ecg_interpreter.models.ecg_data import Rhythm, STSegment
from ecg_interpreter.models.interpretation import Diagnosis, Urgency


@pytest.mark.parametrize(
    ("data_kwargs", "expected_diagnosis", "expected_urgency"),
    [
        pytest.param(
            {"st_segment": STSegment.ELEVATION, "q_wave": True},
            Diagnosis.INFARCTION,
            Urgency.URGENT,
            id="st-elevation-with-q-wave",
        ),
        pytest.param(
            {"st_segment": STSegment.ELEVATION, "q_wave": False},
            Diagnosis.SUSPECTED_INFARCTION,
            Urgency.URGENT,
            id="st-elevation-without-q-wave",
        ),
        pytest.param(
            {"st_segment": STSegment.DEPRESSION},
            Diagnosis.ISCHEMIA,
            Urgency.PLANNED,
            id="st-depression",
        ),
        pytest.param(
            {"rhythm": Rhythm.IRREGULAR},
            Diagnosis.ARRHYTHMIA,
            Urgency.PLANNED,
            id="irregular-rhythm",
        ),
        pytest.param(
            {"q_wave": True},
            Diagnosis.PREVIOUS_INFARCTION,
            Urgency.PLANNED,
            id="q-wave-with-normal-st-and-rhythm",
        ),
        pytest.param(
            {"heart_rate": 59.9},
            Diagnosis.BRADYCARDIA,
            Urgency.PLANNED,
            id="bradycardia",
        ),
        pytest.param(
            {"heart_rate": 60.0},
            Diagnosis.NORMAL,
            Urgency.NONE,
            id="lower-normal-heart-rate-boundary",
        ),
        pytest.param(
            {"heart_rate": 100.0},
            Diagnosis.NORMAL,
            Urgency.NONE,
            id="upper-normal-heart-rate-boundary",
        ),
        pytest.param(
            {"heart_rate": 100.1},
            Diagnosis.TACHYCARDIA,
            Urgency.PLANNED,
            id="tachycardia",
        ),
    ],
)
@allure.feature("Интерпретация ЭКГ")
@allure.title("Интерпретация: {data_kwargs}")
def test_interpret_ecg_returns_expected_interpretation(
    ecg_data_factory, data_kwargs, expected_diagnosis, expected_urgency
):
    ecg_data = ecg_data_factory(**data_kwargs)

    actual = interpret_ecg(ecg_data)

    assert actual.diagnosis == expected_diagnosis, (
        f"Для входных данных {data_kwargs!r} ожидался диагноз "
        f"{expected_diagnosis.value!r}, получен {actual.diagnosis.value!r}"
    )
    assert actual.urgency == expected_urgency, (
        f"Для входных данных {data_kwargs!r} ожидалась срочность "
        f"{expected_urgency.value!r}, получена {actual.urgency.value!r}"
    )


@allure.feature("Интерпретация ЭКГ")
@allure.title("Приоритет элевации ST и зубца Q")
def test_st_elevation_has_priority_over_other_findings(ecg_data_factory):
    ecg_data = ecg_data_factory(
        heart_rate=45.0,
        rhythm=Rhythm.IRREGULAR,
        st_segment=STSegment.ELEVATION,
        q_wave=True,
    )

    actual = interpret_ecg(ecg_data)

    assert actual.diagnosis == Diagnosis.INFARCTION, (
        "При подъёме ST и наличии Q-зубца должен определяться инфаркт, "
        "даже если также присутствуют брадикардия и нерегулярный ритм"
    )
    assert actual.urgency == Urgency.URGENT, (
        "Интерпретация инфаркта должна иметь срочность URGENT"
    )


@allure.feature("Интерпретация ЭКГ")
@allure.title("Ошибка при отсутствии данных ЭКГ")
def test_interpret_ecg_none_data_raises_error():
    with pytest.raises(ValueError) as error:
        interpret_ecg(None)
    assert "Данные ЭКГ не могут быть пустыми" in str(error.value), (
        f"Неожиданное сообщение: {error.value}"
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
@allure.feature("Интерпретация ЭКГ")
@allure.title("Ошибка при некорректной ЧСС: {heart_rate}")
def test_interpret_ecg_invalid_heart_rate_raises_error(ecg_data_factory, heart_rate, message):
    reading = ecg_data_factory(heart_rate=heart_rate)

    with pytest.raises(ValueError) as error:
        interpret_ecg(reading)
    assert message in str(error.value), f"Неожиданное сообщение: {error.value}"
