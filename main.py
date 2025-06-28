from flask import Flask, render_template, jsonify, flash, redirect, url_for
from flask_bootstrap import Bootstrap5
import os
import requests
from flask_wtf import FlaskForm
from wtforms import IntegerField, SubmitField, StringField, SelectField
from wtforms.validators import DataRequired, NumberRange, Optional

app = Flask(__name__)
bootstrap = Bootstrap5(app)

app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')

class FilterLocationForm(FlaskForm):
    name = StringField(label = "Location's Name: ", validators = [Optional()])
    dimension = StringField(label = "Dimension: ", validators = [Optional()])
    search_button = SubmitField(label = "Find Location!")

class FilterEpisodeForm(FlaskForm):
    name = StringField(label = "Episode's Name: ",
                       validators = [DataRequired(message = "Please Enter the Name of the Episode for Cinema Rick to Find!🎥")])
    search_button = SubmitField(label = 'Find Episode')

class FilterCharForm(FlaskForm):
    name = StringField(label = "Character's Name: ")
    status = SelectField(label ="Character's Status", choices = [('alive', 'Alive'), ('dead', 'Dead☠️'), ('unknown', 'Unknown')],
                         default = 'alive', validators = [Optional()])
    species = StringField(label = "Character's Species: ", validators = [Optional()])
    gender = SelectField(label = "Character's Gender", choices = [('female', 'Female'),
                                                                  ('male', 'Male'),
                                                                  ('genderless', 'Genderless'),
                                                                  ('unknown', 'Unknown')],
                         default = 'genderless')
    search_button = SubmitField(label = "Find Character!")

class GetEpisodeForm(FlaskForm):
    episode_num = IntegerField(label = 'Episode Number: ',
                               validators =
                               [DataRequired(message =
                                             "Please Enter an Episode to Portal Into!🌌"),
                                NumberRange(min = 1)])
    search_button = SubmitField(label = 'Find Episode!')

class FindCharacterForm(FlaskForm):
    character_id = IntegerField(label = 'Character ID: ',
                               validators =
                               [DataRequired(message =
                                             "Please Enter a Character id for Detective Rick to Analyse!🔍"),
                                NumberRange(min = 1)])
    search_button = SubmitField(label='Find Character!')

class FindLocationForm(FlaskForm):
    location_id = IntegerField(label = 'Location ID: ',
                               validators =
                               [DataRequired(message =
                                             "Please Enter a Location id for Explorer Rick to Explore!🗺️"),
                               NumberRange(min = 1)])
    search_loc_button = SubmitField(label='Find Location!')


@app.route("/")
def homepage():
    return render_template('index.html')

@app.route("/episodes", methods = ['GET', 'POST'])
def episodes_page():
    return render_template('episodes.html')

@app.route("/get-all-episodes")
def get_all_episodes():
    get_all_episodes_url = 'https://rickandmortyapi.com/api/episode'
    request = requests.get(get_all_episodes_url)
    result = request.json()
    return jsonify(result)

@app.route("/find-episode", methods = ['GET', 'POST'])
def find_episode():
    find_episode_form = GetEpisodeForm()

    if find_episode_form.validate_on_submit():
        episode_detail_url = f'https://rickandmortyapi.com/api/episode/{find_episode_form.episode_num.data}'
        request = requests.get(episode_detail_url)
        result = request.json()
        return jsonify(result)

    return render_template("get_episode.html", form = find_episode_form)

@app.route('/characters')
def characters_page():
    return render_template('characters.html')

@app.route("/get-all-characters")
def get_all_characters():
    get_all_characters_url = 'https://rickandmortyapi.com/api/character'
    request = requests.get(get_all_characters_url)
    result = request.json()
    return jsonify(result)

@app.route("/find-characters", methods = ['GET', 'POST'])
def find_character():
    find_char_form = FindCharacterForm()

    if find_char_form.validate_on_submit():
        episode_detail_url = f'https://rickandmortyapi.com/api/character/{find_char_form.character_id.data}'
        request = requests.get(episode_detail_url)
        result = request.json()
        return jsonify(result)

    return render_template("get_character.html", form = find_char_form)

@app.route("/filter-search/<string:query>", methods = ['GET', 'POST'])
def filter_search(query):
    filter_form = None
    if query == 'char':
        filter_form = FilterCharForm()
        if filter_form.validate_on_submit():
            filter_char_url = f"https://rickandmortyapi.com/api/character"
            name = filter_form.name.data
            species = filter_form.species.data
            gender = filter_form.gender.data
            status = filter_form.status.data

            primary_params = {"name": name,
                              "status" : status, "species" : species,
                              "gender" : gender}
            params = {}
            for key, value in primary_params.items():
                if value != '':
                    params[key] = value
                else:
                    pass

            request = requests.get(url = filter_char_url, params = params)
            result = request.json()
            return jsonify(result)
    elif query == 'episode':
        filter_form = FilterEpisodeForm()
        if filter_form.validate_on_submit():
            name = filter_form.name.data
            episode_filter_url = "https://rickandmortyapi.com/api/episode"
            params = {'name' : name}
            request = requests.get(url = episode_filter_url, params = params)
            result = request.json()
            return jsonify(result)

    elif query == 'loc':
        filter_form = FilterLocationForm()
        if filter_form.validate_on_submit():
            if filter_form.name.data == '' and filter_form.dimension.data == '':
                flash(message = "Please Input At Least One of the Two Fields"
                                " for Explorer Rick!")
                return redirect(url_for('filter_search', query = 'loc'))
            else:
                name = filter_form.name.data
                dimension = filter_form.dimension.data
                primary_params = {'name' : name, 'dimension' : dimension}
                params = {}
                for key, value in primary_params.items():
                    if value != '':
                        params[key] = value
                    else:
                        pass
                location_filter_url = 'https://rickandmortyapi.com/api/location'
                request = requests.get(url = location_filter_url, params = params)
                result = request.json()
                return jsonify(result)

    return render_template("filter_query.html", form = filter_form)

@app.route('/locations')
def locations_page():
    return render_template('locations.html')

@app.route("/get-all-locations")
def get_all_locations():
    get_all_locations_url = 'https://rickandmortyapi.com/api/location'
    request = requests.get(get_all_locations_url)
    result = request.json()
    return jsonify(result)

@app.route("/find-locations", methods = ['GET', 'POST'])
def find_location():
    find_loc_form = FindLocationForm()

    if find_loc_form.validate_on_submit():
        episode_detail_url = f'https://rickandmortyapi.com/api/location/{find_loc_form.location_id.data}'
        request = requests.get(episode_detail_url)
        result = request.json()
        return jsonify(result)

    return render_template("get_location.html", form = find_loc_form)

if __name__ == "__main__":
    app.run(debug = True)