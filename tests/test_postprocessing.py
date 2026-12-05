from alpr.postprocessing import check_plate


def test_valid_car_plate_keeps_raw_and_canonical():
    result = check_plate("51A-123.45")
    assert result.status == "valid"
    assert result.canonical == "51A12345"
    assert result.raw_text == "51A-123.45"
    assert result.pattern == "car_1letter_5digit"
    assert result.suggestions == ()


def test_two_letter_series():
    result = check_plate("30ld-123.45")
    assert result.status == "valid"
    assert result.canonical == "30LD12345"
    assert result.pattern == "car_2letter_5digit"


def test_invalid_when_too_short():
    result = check_plate("51A")
    assert result.status == "invalid"
    assert result.suggestions == ()


def test_uncertain_does_not_rewrite_characters():
    result = check_plate("51A-123.4O")
    assert result.status == "uncertain"
    assert result.canonical == "51A1234O"
    assert "51A12340" in result.suggestions


def test_empty_is_invalid():
    assert check_plate("   ").status == "invalid"
