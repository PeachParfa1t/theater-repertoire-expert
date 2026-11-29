import pytest

from app.examples import BASE
from app.validation import validate_form


@pytest.mark.parametrize('url', ['/', '/knowledge', '/about', '/?example=ready'])
def test_pages(client, url):
    response = client.get(url)
    assert response.status_code == 200
    assert 'text/html' in response.content_type


def test_unknown_example(client):
    assert client.get('/?example=missing').status_code == 404


def test_form_submission_explains_decision(client):
    response = client.post('/', data=BASE)
    text = response.get_data(as_text=True)
    assert response.status_code == 200
    assert 'Рекомендуется включить' in text
    assert 'chain-R40' in text
    assert 'chain-R26' in text
    assert 'chain-R34' in text
    assert 'Полный журнал' in text
    assert 'action="/#result"' in text


def test_invalid_submission_preserves_fields_and_has_no_decision(client):
    response = client.post('/', data={**BASE, 'budget_available': '-1'})
    text = response.get_data(as_text=True)
    assert response.status_code == 422
    assert 'aria-invalid="true"' in text
    assert 'Новая музыкальная постановка' in text
    assert 'id="result"' not in text


def test_name_is_html_escaped(client):
    response = client.post('/', data={**BASE, 'name': '<script>alert(1)</script>'})
    text = response.get_data(as_text=True)
    assert '<script>alert(1)</script>' not in text
    assert '&lt;script&gt;' in text


def test_every_rule_is_visible(client):
    text = client.get('/knowledge').get_data(as_text=True)
    for number in range(1, 41):
        assert f'id="R{number:02}"' in text
    assert text.index('>Сводная оценка</th>') < text.index('>Рекомендация</th>')


@pytest.mark.parametrize('key, value', [
    ('budget_required', 'NaN'), ('budget_required', 'Infinity'),
    ('budget_available', '1e10'), ('budget_available', '1000000001'),
    ('budget_available', '1.001'), ('budget_available', ''),
    ('rehearsal_required', '1.5'), ('rehearsal_available', '366'),
    ('expected_occupancy', '101'), ('expected_occupancy', '-1'),
    ('artistic_score', '6'), ('rights', 'other'), ('name', '   '), ('name', 'X' * 121),
])
def test_validation(key, value):
    _, errors = validate_form({**BASE, key: value})
    assert key in errors


def test_comma_in_money_and_unknown_demand():
    facts, errors = validate_form({**BASE, 'budget_required': '12,30', 'expected_occupancy': ''})
    assert not errors
    assert str(facts['budget_required']) == '12.30'
    assert facts['expected_occupancy'] is None
