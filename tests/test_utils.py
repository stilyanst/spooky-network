import utils


def test_is_valid_ip_mask():
    assert utils.is_valid_ip_mask("192.168.1.1/24")
    assert utils.is_valid_ip_mask("10.0.0.1/8")
    assert utils.is_valid_ip_mask("192.168.1.1/32")


def test_invalid_ip_mask():
    assert not utils.is_valid_ip_mask("999.168.1.1/24")
    assert not utils.is_valid_ip_mask("192.168.1.1/33")
    assert not utils.is_valid_ip_mask("192.168.1/24")
    assert not utils.is_valid_ip_mask("192.168.1.1")
