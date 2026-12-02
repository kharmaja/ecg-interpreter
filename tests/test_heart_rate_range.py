import re

import allure
import pytest

from ecg_interpreter.ecg.heart_rate_analyser import heart_rate_range


@pytest.mark.parametrize(
    ("heart_rates", "expected"),
    [
        pytest.param([75.0], (75.0, 75.0), id="one-reading"),
        pytest.param([100.0, 60.0, 80.0], (60.0, 100.0), id="unordered-readings"),
        pytest.param([0.0, 300.0], (0.0, 300.0), id="boundary-values"),
    ],
)
@allure.feature("Диапазон ЧСС")
@allure.title("Минимальная и максимальная ЧСС: {heart_rates}")
def test_heart_rate_range_returns_minimum_and_maximum(ecg_data_factory, heart_rates, expected):
    dataset = [ecg_data_factory(heart_rate=rate) for rate in heart_rates]

    assert heart_rate_range(dataset) == pytest.approx(expected), (
        f"Для ЧСС {heart_rates} ожидался диапазон {expected}"
    )


@pytest.mark.parametrize(
    ("dataset", "exception_type", "message"),
    [
        pytest.param(
            [],
            ValueError,
            "min\\(\\) iterable argument is empty",
            id="empty-list",
        ),
        pytest.param(
            None,
            TypeError,
            "NoneType.*not iterable",
            id="none",
        ),
    ],
)
@allure.feature("Диапазон ЧСС")
@allure.title("Ошибка для некорректного набора: {dataset}")
def test_heart_rate_range_invalid_dataset_raises_error(
    dataset, exception_type, message
):
    with pytest.raises(exception_type) as error:
        heart_rate_range(dataset)
    assert re.search(message, str(error.value)), f"Неожиданное сообщение: {error.value}"


@pytest.mark.parametrize(
    ("heart_rates", "expected"),
    [
        pytest.param([-10.0, 70.0], (-10.0, 70.0), id="negative-heart-rate"),
        pytest.param([100.0, 400.0], (100.0, 400.0), id="heart-rate-above-300"),
    ],
)
@allure.feature("Диапазон ЧСС")
@allure.title("Диапазон без проверки отдельных значений: {heart_rates}")
def test_heart_rate_range_does_not_validate_individual_rates(
    ecg_data_factory, heart_rates, expected
):
    dataset = [ecg_data_factory(heart_rate=rate) for rate in heart_rates]

    assert heart_rate_range(dataset) == pytest.approx(expected), (
        f"Для ЧСС {heart_rates} ожидался диапазон {expected}"
    )
