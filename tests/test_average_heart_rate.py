import allure
import pytest

from ecg_interpreter.ecg.heart_rate_analyser import average_heart_rate
from ecg_interpreter.models.ecg_data import ECGData


@pytest.mark.parametrize(
    ("heart_rates", "expected"),
    [
        pytest.param([75.0], 75.0, id="one-instance"),
        pytest.param([60.0, 80.0, 100.0], 80.0, id="three-readings"),
        pytest.param([0.0, 300.0], 150.0, id="boundary-values"),    
    ],
)
@allure.feature("Средняя ЧСС")
@allure.title("Расчёт среднего: {heart_rates}")
def test_average_heart_rate_returns_mean(ecg_data_factory, heart_rates, expected):
    dataset = [ecg_data_factory(heart_rate=rate) for rate in heart_rates]

    assert average_heart_rate(dataset) == pytest.approx(expected), (
        f"Для ЧСС {heart_rates} ожидалось среднее {expected}"
    )

@pytest.mark.parametrize(
    "dataset",
    [
        pytest.param([], id="empty-list"),
        pytest.param(None, id="none"),
    ],
)
@allure.feature("Средняя ЧСС")
@allure.title("Ошибка для пустого набора: {dataset}")
def test_average_heart_rate_empty_dataset_raises_error(dataset):
    with pytest.raises(ValueError) as error:
        average_heart_rate(dataset)
    assert "Список измерений не может быть пустым" in str(error.value), (
        f"Неожиданное сообщение: {error.value}"
    )



@pytest.mark.parametrize(
    ("heart_rates", "expected"),
    [
        pytest.param([-10.0, 70.0], 30.0, id="negative-heart-rate"),
        pytest.param([100.0, 400.0], 250.0, id="heart-rate-above-300"),
    ],
)
@allure.feature("Средняя ЧСС")
@allure.title("Расчёт без проверки отдельных значений: {heart_rates}")
def test_average_heart_rate_does_not_validate_individual_rates(
    ecg_data_factory, heart_rates, expected
):
    dataset = [ecg_data_factory(heart_rate=rate) for rate in heart_rates]

    assert average_heart_rate(dataset) == pytest.approx(expected), (
        f"Для ЧСС {heart_rates} ожидалось среднее {expected}"
    )
