import pytest

from ecg_interpreter.models.ecg_data import ECGData


@pytest.fixture
def ecg_data_factory():
    """Создаёт ECGData с безопасными значениями по умолчанию."""
    def factory(
        heart_rate=75.0,
        rhythm=None,
        st_segment=None,
        q_wave=False,
    ):
        from ecg_interpreter.models.ecg_data import Rhythm, STSegment

        return ECGData(
            heart_rate=heart_rate,
            rhythm=rhythm if rhythm is not None else Rhythm.REGULAR,
            st_segment=st_segment if st_segment is not None else STSegment.NORMAL,
            q_wave=q_wave,
        )

    return factory
