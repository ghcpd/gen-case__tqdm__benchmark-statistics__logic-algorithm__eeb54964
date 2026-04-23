"""Test that format_meter produces correct remaining time display."""
from tqdm.std import tqdm


def test_format_meter_remaining_time():
    """
    Verify that progress bar remaining time is computed correctly
    by format_meter. The remaining time should truncate fractional
    seconds rather than rounding them.
    """
    # 231/1000 iterations, 392 seconds elapsed
    # rate = 231/392 ≈ 0.58928 it/s → inv_rate ≈ 1.697 s/it
    # remaining = (1000-231)/rate ≈ 1304.9 seconds = 21 min 44.9 s
    # The seconds portion should be truncated to 44, not rounded to 45
    result = tqdm.format_meter(231, 1000, 392)
    assert "21:44" in result, (
        f"Expected remaining time '21:44' in progress bar output, got: {result}"
    )
