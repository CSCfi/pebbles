import logging

import flask_restful as restful
from flask import abort, request
from flask_restful import reqparse, fields, marshal, marshal_with

from pebbles.forms import ServiceAnnouncementForm
from pebbles.models import db, ServiceAnnouncement
from pebbles.utils import requires_admin
from pebbles.views.commons import auth


SERVICE_ANNOUNCEMENT_FIELDS = {
    'id': fields.String,
    'subject': fields.String,
    'content': fields.String,
    'level': fields.Integer,
    'targets': fields.String,
    'is_enabled': fields.Boolean,
    'is_public': fields.Boolean,
    'is_dismissible': fields.Boolean,
    'created_at': fields.DateTime(dt_format='iso8601'),
    'updated_at': fields.DateTime(dt_format='iso8601'),
}


def is_field_sent(name):
    # BooleanField reads a missing key as False, so check the raw JSON
    return name in (request.get_json(silent=True) or {})


class ServiceAnnouncementList(restful.Resource):
    parser = reqparse.RequestParser()

    @auth.login_required
    @marshal_with(SERVICE_ANNOUNCEMENT_FIELDS)
    def get(self):
        query = ServiceAnnouncement.query
        query = query.filter(ServiceAnnouncement.is_enabled)
        announcements = query.all()
        return announcements


class ServiceAnnouncementListPublic(restful.Resource):
    parser = reqparse.RequestParser()

    @marshal_with(SERVICE_ANNOUNCEMENT_FIELDS)
    def get(self):
        query = ServiceAnnouncement.query
        query = query.filter(ServiceAnnouncement.is_enabled, ServiceAnnouncement.is_public)
        announcements = query.all()
        return announcements


class ServiceAnnouncementListAdmin(restful.Resource):
    parser = reqparse.RequestParser()

    @auth.login_required
    @requires_admin
    @marshal_with(SERVICE_ANNOUNCEMENT_FIELDS)
    def get(self):
        query = ServiceAnnouncement.query
        announcements = query.all()
        return announcements

    @auth.login_required
    @requires_admin
    def post(self):
        form = ServiceAnnouncementForm()
        if not form.validate_on_submit():
            logging.warning("validation error on post new service_announcement")
            return form.errors, 422

        announcement = ServiceAnnouncement(form.subject.data, form.content.data, form.level.data,
                                           form.targets.data, form.is_enabled.data, form.is_public.data,
                                           form.is_dismissible.data if is_field_sent('is_dismissible') else True)

        db.session.add(announcement)
        db.session.commit()

        return marshal(announcement, SERVICE_ANNOUNCEMENT_FIELDS)


class ServiceAnnouncementViewAdmin(restful.Resource):

    @auth.login_required
    @requires_admin
    def put(self, service_announcement_id):
        announcement = ServiceAnnouncement.query.filter_by(id=service_announcement_id).first()
        if not announcement:
            abort(404)

        form = ServiceAnnouncementForm()
        if not form.validate_on_submit():
            logging.warning("validation error on update service_announcement")
            return form.errors, 422

        announcement.subject = form.subject.data
        announcement.content = form.content.data
        announcement.level = form.level.data
        announcement.targets = form.targets.data
        announcement.is_enabled = form.is_enabled.data
        announcement.is_public = form.is_public.data
        if is_field_sent('is_dismissible'):
            announcement.is_dismissible = form.is_dismissible.data

        db.session.commit()

        return marshal(announcement, SERVICE_ANNOUNCEMENT_FIELDS)

    @auth.login_required
    @requires_admin
    def delete(self, service_announcement_id):
        announcement = ServiceAnnouncement.query.filter_by(id=service_announcement_id).first()
        if not announcement:
            abort(404)
        db.session.delete(announcement)
        db.session.commit()
