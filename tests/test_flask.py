from datetime import date

import pytest
from flask import Flask

from pebbles.app import create_app
from pebbles.config import TestConfig
from tests.conftest import PrimaryData, RequestMaker


def test_headers(app: Flask, rmaker: RequestMaker, pri_data: PrimaryData):
    """Test that we set headers for content caching and security"""
    response = rmaker.make_request(path='/api/v1/config')

    required_headers = ('Cache-Control', 'Expires', 'Strict-Transport-Security', 'Content-Security-Policy')
    for h in required_headers:
        assert h in response.headers.keys()


@pytest.mark.parametrize('version', ['', 'v2', '2026.10', '2026-01_rev.B', 'x' * 64])
def test_agreement_version_is_accepted(version):
    config = TestConfig()
    config.AGREEMENT_VERSION = version
    assert create_app(config).config['AGREEMENT_VERSION'] == version


@pytest.mark.parametrize('version', [
    0, 2, 2026.1, False, date(2026, 5, 1), 'x' * 65, 'v2\n', ' v2', 'v 2', 'v2\t', 'v2&x=1', 'v\u00e4'])
def test_invalid_agreement_version_fails_startup(version):
    config = TestConfig()
    config.AGREEMENT_VERSION = version
    with pytest.raises(ValueError, match='AGREEMENT_VERSION'):
        create_app(config)
