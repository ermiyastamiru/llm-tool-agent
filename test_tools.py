from agent import calculator, save_note, list_notes


def test_calculator():
    assert calculator("2 + 3 * 4") == "14"
    assert calculator("-(2 ** 3)") == "-8"


def test_calculator_rejects_code():
    try:
        calculator("__import__('os')")
    except ValueError:
        return
    raise AssertionError("should reject non-arithmetic input")


def test_notes():
    save_note("buy coffee")
    assert "buy coffee" in list_notes()
