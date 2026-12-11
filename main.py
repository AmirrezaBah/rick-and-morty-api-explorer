from flask import Flask, render_template, jsonify, flash, redirect, url_for, request, abort
from flask_bootstrap import Bootstrap5
import os
import secrets
import requests
from flask_wtf import FlaskForm, CSRFProtect
from wtforms import IntegerField, SubmitField, StringField, SelectField
from wtforms.validators import InputRequired, DataRequired, NumberRange, Optional

app = Flask(__name__)
Bootstrap5(app)

# Use a configured secret for stable sessions; otherwise generate one for local use.
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY') or secrets.token_hex(32)
CSRFProtect(app)
API_BASE = 'https://rickandmortyapi.com/api'
API_TIMEOUT = 10


def trimmed(value):
    return value.strip() if isinstance(value, str) else value


class FilterLocationForm(FlaskForm):
    name = StringField('Location name', filters=[trimmed], validators=[Optional()])
    dimension = StringField('Dimension', filters=[trimmed], validators=[Optional()])
    search_button = SubmitField('Find Location!')


class FilterEpisodeForm(FlaskForm):
    name = StringField('Episode name', filters=[trimmed], validators=[DataRequired()])
    search_button = SubmitField('Find Episode!')


class FilterCharForm(FlaskForm):
    name = StringField('Character name', filters=[trimmed], validators=[Optional()])
    status = SelectField('Status', choices=[
        ('', 'Any'), ('alive', 'Alive'), ('dead', 'Dead'), ('unknown', 'Unknown')
    ], default='', validators=[Optional()])
    species = StringField('Species', filters=[trimmed], validators=[Optional()])
    gender = SelectField('Gender', choices=[
        ('', 'Any'), ('female', 'Female'), ('male', 'Male'),
        ('genderless', 'Genderless'), ('unknown', 'Unknown')
    ], default='', validators=[Optional()])
    search_button = SubmitField('Find Character!')


class GetEpisodeForm(FlaskForm):
    episode_num = IntegerField('Episode ID', validators=[InputRequired(), NumberRange(min=1)])
    search_button = SubmitField('Find Episode!')


class FindCharacterForm(FlaskForm):
    character_id = IntegerField('Character ID', validators=[InputRequired(), NumberRange(min=1)])
    search_button = SubmitField('Find Character!')


class FindLocationForm(FlaskForm):
    location_id = IntegerField('Location ID', validators=[InputRequired(), NumberRange(min=1)])
    search_loc_button = SubmitField('Find Location!')


def fetch_api(resource, params=None):
    """Forward a request to the fixed public API and return a JSON response."""
    try:
        response = requests.get(f'{API_BASE}/{resource}', params=params, timeout=API_TIMEOUT)
    except requests.Timeout:
        return jsonify(error='The upstream API timed out.'), 504
    except requests.RequestException:
        return jsonify(error='Could not reach the upstream API.'), 502

    if response.status_code == 429:
        return jsonify(error='The upstream API is rate-limiting requests. Try again later.'), 503
    if response.status_code >= 500:
        return jsonify(error='The upstream API is temporarily unavailable.'), 502

    try:
        result = response.json()
    except ValueError:
        return jsonify(error='The upstream API returned invalid JSON.'), 502

    if not isinstance(result, dict):
        return jsonify(error='The upstream API returned an unexpected response.'), 502
    return jsonify(result), response.status_code


def list_resource(resource):
    # List endpoints return one API page at a time, not the entire catalogue.
    raw_page = request.args.get('page', '1')
    try:
        page = int(raw_page)
        if page < 1:
            raise ValueError
    except ValueError:
        return jsonify(error='Page must be a positive integer.'), 400
    return fetch_api(resource, params={'page': page})


@app.route('/')
def homepage():
    return render_template('index.html')


@app.route('/episodes')
def episodes_page():
    return render_template('episodes.html')


@app.route('/get-all-episodes')
def get_all_episodes():
    return list_resource('episode')


@app.route('/find-episode', methods=['GET', 'POST'])
def find_episode():
    form = GetEpisodeForm()
    if form.validate_on_submit():
        return fetch_api(f'episode/{form.episode_num.data}')
    return render_template('get_episode.html', form=form)


@app.route('/characters')
def characters_page():
    return render_template('characters.html')


@app.route('/get-all-characters')
def get_all_characters():
    return list_resource('character')


@app.route('/find-characters', methods=['GET', 'POST'])
def find_character():
    form = FindCharacterForm()
    if form.validate_on_submit():
        return fetch_api(f'character/{form.character_id.data}')
    return render_template('get_character.html', form=form)


@app.route('/filter-search/<string:query>', methods=['GET', 'POST'])
def filter_search(query):
    if query == 'char':
        form = FilterCharForm()
        resource = 'character'
        fields = ('name', 'species', 'gender', 'status')
    elif query == 'episode':
        form = FilterEpisodeForm()
        resource = 'episode'
        fields = ('name',)
    elif query == 'loc':
        form = FilterLocationForm()
        resource = 'location'
        fields = ('name', 'dimension')
    else:
        abort(404)

    if form.validate_on_submit():
        params = {name: form[name].data for name in fields if form[name].data}
        if query == 'loc' and not params:
            flash('Enter a location name or dimension.')
            return redirect(url_for('filter_search', query='loc'))
        return fetch_api(resource, params=params)

    return render_template('filter_query.html', form=form, resource=resource)


@app.route('/locations')
def locations_page():
    return render_template('locations.html')


@app.route('/get-all-locations')
def get_all_locations():
    return list_resource('location')


@app.route('/find-locations', methods=['GET', 'POST'])
def find_location():
    form = FindLocationForm()
    if form.validate_on_submit():
        return fetch_api(f'location/{form.location_id.data}')
    return render_template('get_location.html', form=form)


if __name__ == '__main__':
    app.run()
