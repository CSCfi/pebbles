import json
from datetime import datetime

from pebbles.models import ServiceAnnouncement, db
from tests.conftest import PrimaryData, RequestMaker


def test_get_service_announcements_public(rmaker: RequestMaker, pri_data: PrimaryData):
    # anonymous
    response = rmaker.make_request(
        path='/api/v1/service_announcements_public'
    )
    assert response.status_code == 200
    assert len(response.json) == 1
    announcement = response.json[0]
    assert announcement['id'] == pri_data.known_announcement_id
    assert announcement['subject'] == '1st Service announcement'
    assert announcement['content'] == '1st Service announcement'
    assert announcement['level'] == 1
    assert announcement['targets'] == 'welcome'
    assert announcement['is_enabled'] is True
    assert announcement['is_public'] is True
    assert announcement['is_dismissible'] is True
    assert announcement['created_at']
    assert announcement['updated_at']

    # user
    response = rmaker.make_authenticated_user_request(
        path='/api/v1/service_announcements_public'
    )
    assert response.status_code == 200
    assert len(response.json) == 1


def test_get_service_announcements(rmaker: RequestMaker, pri_data: PrimaryData):
    # anonymous
    response = rmaker.make_request(
        path='/api/v1/service_announcements'
    )
    assert response.status_code == 401

    # user
    response = rmaker.make_authenticated_user_request(
        path='/api/v1/service_announcements'
    )
    assert response.status_code == 200
    assert len(response.json) == 2

    # workspace-owner
    response = rmaker.make_authenticated_workspace_owner_request(
        path='/api/v1/service_announcements'
    )
    assert response.status_code == 200
    assert len(response.json) == 2

    # admin
    response = rmaker.make_authenticated_admin_request(
        path='/api/v1/service_announcements'
    )
    assert response.status_code == 200
    assert len(response.json) == 2


def test_get_service_announcements_admin(rmaker: RequestMaker, pri_data: PrimaryData):
    # workspace-owner
    response = rmaker.make_authenticated_workspace_owner_request(
        path='/api/v1/service_announcements_admin'
    )
    assert response.status_code == 403

    # admin
    response = rmaker.make_authenticated_admin_request(
        path='/api/v1/service_announcements_admin'
    )
    assert response.status_code == 200
    assert len(response.json) == 4


def test_update_service_announcement_admin(rmaker: RequestMaker, pri_data: PrimaryData):
    announcement = ServiceAnnouncement.query.filter_by(id=pri_data.known_announcement_id).first()
    announcement.updated_at = datetime(2000, 1, 1)
    db.session.commit()

    new_subject = 'Service AnnouncementABC'

    # workspace-owner
    response = rmaker.make_authenticated_workspace_owner_request(
        method='PUT',
        path='/api/v1/service_announcements_admin/%s' % pri_data.known_announcement_id,
        data=json.dumps(dict(
            subject=new_subject,
            content='XXX',
            level=3,
            targets='applications-header',
            is_enabled=True,
            is_public=True
        ))
    )
    assert response.status_code == 403

    # admin
    response = rmaker.make_authenticated_admin_request(
        method='PUT',
        path='/api/v1/service_announcements_admin/%s' % pri_data.known_announcement_id,
        data=json.dumps(dict(
            subject=new_subject,
            content='XXX',
            level=3,
            targets='applications-header',
            is_enabled=True,
            is_public=True,
            is_dismissible=False
        ))
    )
    assert response.status_code == 200
    assert response.json['subject'] == new_subject
    assert response.json['content'] == 'XXX'
    assert response.json['is_dismissible'] is False
    assert not response.json['updated_at'].startswith('2000-01-01')

    # missing key keeps the current value; start from True so the old behaviour (False) would fail
    put_data = dict(
        subject=new_subject,
        content='XXX',
        level=3,
        targets='applications-header',
        is_enabled=True,
        is_public=True,
    )
    path = '/api/v1/service_announcements_admin/%s' % pri_data.known_announcement_id
    response = rmaker.make_authenticated_admin_request(
        method='PUT', path=path, data=json.dumps(dict(put_data, is_dismissible=True))
    )
    assert response.status_code == 200
    assert response.json['is_dismissible'] is True

    response = rmaker.make_authenticated_admin_request(
        method='PUT', path=path, data=json.dumps(dict(put_data, is_enabled=False))
    )
    assert response.status_code == 200
    assert response.json['is_enabled'] is False
    assert response.json['is_dismissible'] is True

    response = rmaker.make_authenticated_admin_request(
        method='PUT', path=path, data=json.dumps(dict(put_data, level=5))
    )
    assert response.status_code == 422
    assert 'level' in response.json


def test_delete_service_announcement_admin(rmaker: RequestMaker, pri_data: PrimaryData):
    # workspace-owner
    response = rmaker.make_authenticated_workspace_owner_request(
        method='DELETE',
        path='/api/v1/service_announcements_admin/%s' % pri_data.known_announcement_id
    )
    assert response.status_code == 403

    response = rmaker.make_request(
        path='/api/v1/service_announcements_public'
    )
    assert response.status_code == 200
    filtered = list(filter(lambda x: x['id'] == pri_data.known_announcement_id, response.json))
    assert filtered[0]['id'] == pri_data.known_announcement_id

    # admin
    response = rmaker.make_authenticated_admin_request(
        method='DELETE',
        path='/api/v1/service_announcements_admin/%s' % pri_data.known_announcement_id
    )
    assert response.status_code == 200

    response = rmaker.make_request(
        path='/api/v1/service_announcements_public'
    )
    assert response.status_code == 200
    assert len(response.json) == 0


def test_post_service_announcement_admin(rmaker: RequestMaker, pri_data: PrimaryData):
    data = {
        'subject': 'test subject',
        'content': 'test announcement',
        'level': 4,
        'targets': 'welcome-header',
        'is_enabled': True,
        'is_public': True
    }

    # anonymous
    response = rmaker.make_request(
        method='POST',
        path='/api/v1/service_announcements_admin',
        data=json.dumps(data)
    )
    assert response.status_code == 401

    # user
    response = rmaker.make_authenticated_user_request(
        method='POST',
        path='/api/v1/service_announcements_admin',
        data=json.dumps(data)
    )
    assert response.status_code == 403

    # workspace-owner
    response = rmaker.make_authenticated_workspace_owner_request(
        method='POST',
        path='/api/v1/service_announcements_admin',
        data=json.dumps(data)
    )
    assert response.status_code == 403

    # admin
    response = rmaker.make_authenticated_admin_request(
        method='POST',
        path='/api/v1/service_announcements_admin',
        data=json.dumps(data)
    )
    assert response.status_code == 200

    # level outside the styled range 1-4
    for level in (0, 5):
        response = rmaker.make_authenticated_admin_request(
            method='POST',
            path='/api/v1/service_announcements_admin',
            data=json.dumps(dict(data, level=level))
        )
        assert response.status_code == 422
        assert 'level' in response.json

    response = rmaker.make_authenticated_user_request(
        path='/api/v1/service_announcements_public'
    )
    assert response.status_code == 200
    assert len(response.json) == 2


def test_post_service_announcement_dismissible_admin(rmaker: RequestMaker, pri_data: PrimaryData):
    data = dict(
        subject='test subject',
        content='test announcement',
        level=1,
        targets='welcome',
        is_enabled=True,
        is_public=True,
    )

    for is_dismissible in (True, False):
        response = rmaker.make_authenticated_admin_request(
            method='POST', path='/api/v1/service_announcements_admin',
            data=json.dumps(dict(data, is_dismissible=is_dismissible))
        )
        assert response.status_code == 200
        assert response.json['is_dismissible'] is is_dismissible

    # missing key falls back to the model default
    response = rmaker.make_authenticated_admin_request(
        method='POST', path='/api/v1/service_announcements_admin', data=json.dumps(data)
    )
    assert response.status_code == 200
    assert response.json['is_dismissible'] is True
