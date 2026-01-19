from flask import Flask, render_template
from flask import request, redirect, send_from_directory
from objects import e,m, load_object,save_object, heat_loss_factors_list, Projects
from flask import g
from shutil import copyfile
from openpyxl import load_workbook
import datetime
import os

wb = load_workbook(filename = 'weather_data.xlsx')
ws = wb['Sheet']


if not os.path.exists("backup"):
    os.makedirs("backup")

app = Flask(__name__,static_url_path='')

try:
    p = load_object("save.pkl")
    print("Loaded existing project data")
except FileNotFoundError:
    print("No existing project data found, creating new project")
    p = Projects()
    p.e = e
except Exception as ex:
    print(f"Error loading project data: {ex}, creating new project")
    p = Projects()
    p.e = e

@app.route("/elementi")
def elementi():
    return render_template('elementi.html',elements=p.e.elements, materials=m.materials)

@app.route("/add_layer/<element_name>",methods = ["POST"])
def add_layer(element_name):
    material = request.form["material"]
    material_type = material.split("|")[0]
    material_name = material.split("|")[1]
    thickness = float(request.form["thickness"])
    conductivity = m.materials[material_type][material_name]
    try:
        p.e.elements[element_name].add_layer(material_name,thickness,conductivity)
    except Exception as f:
        if "Cannot add layers to pre-configured elements" in str(f):
            return "Cannot add layers to existing elements"
        else:
            raise
    print (p.e.elements[element_name].layers)
    print(p.e.elements[element_name].transmittance)
    return redirect("/elementi")

@app.route('/remove_layer/<element_name>/<layer_name>', methods = ["POST"])
def remove_layer(element_name,layer_name):
    p.e.elements[element_name].remove_layer(layer_name)
    return redirect("/elementi")

@app.route('/add_element', methods = ['POST'])
def add_element():
    element_name = request.form["element_name"]
    element_type = request.form["element_type"]
    p.e.add_element(element_name,element_type)
    return redirect('/elementi')

@app.route("/remove_element/<element_name>",methods=["POST"])
def remove_element(element_name):
    p.e.remove_element(element_name)
    return redirect("/elementi")

@app.route("/")
def home():
    return render_template('howto.html')

@app.route("/buildings")
def buildings():
    return render_template('stavbe.html', projects=p.buildings, heat_loss_factors_list=heat_loss_factors_list, elements=p.e.elements)

@app.route("/static/<path:path>")
def return_static(path):
    return send_from_directory('static', path)

@app.route("/howto")
def howto():
    return render_template('howto.html')

@app.route('/remove_building', methods = ['POST'])
def remove_building():
    building_name = request.form["odstrani_stavbo_button"]
    p.remove_building(building_name)
    return redirect('/buildings')

@app.route('/add_building', methods = ['POST'])
def add_building():
    building_name = request.form["building_name"]
    thermal_factor = float(request.form["thermal_factor"])
    external_temperature = float(request.form["external_temperature"])
    p.add_building(building_name,thermal_factor,external_temperature)
    return redirect('/buildings')

@app.route('/change_building_data', methods = ['POST'])
def change_building_data():
    print(request)
    building_name = request.form["building_name"]
    thermal_factor = float(request.form["thermal_factor"])
    external_temperature = float(request.form["external_temperature"])
    p.buildings[building_name].thermal_factor = thermal_factor
    p.buildings[building_name].external_temperature = external_temperature
    #p.add_building(building_name,thermal_factor)
    return redirect('/buildings')

@app.route('/add_room/<building_name>', methods = ['POST'])
def add_room(building_name):
    print("add room", building_name)
    room_name = request.form["room_name"].strip()
    if not room_name:
        return "Room name cannot be empty", 400

    try:
        min_air_exchange = float(request.form["min_air_exchange"])
        volume = float(request.form["volume"])
        floor_area = float(request.form["floor_area"])
        internal_temperature = float(request.form["internal_temperature"])
    except ValueError:
        return "Invalid numerical data", 400

    higher_temp_room = "higher_temp_room" in request.form

    p.buildings[building_name].add_room(
        room_name,min_air_exchange,volume,higher_temp_room,floor_area,internal_temperature)
    return redirect('/buildings')

@app.route('/change_room_data/<building_name>/<room_name>', methods = ['POST'])
def change_room_data(building_name,room_name):
    print("change room data", building_name, room_name)

    try:
        min_air_exchange = float(request.form["min_air_exchange"])
        volume = float(request.form["volume"])
        floor_area = float(request.form["floor_area"])
        internal_temperature = float(request.form["internal_temperature"])
    except ValueError:
        return "Invalid numerical data", 400

    higher_temp_room = "higher_temp_room" in request.form

    print(room_name,min_air_exchange,volume,higher_temp_room,floor_area)
    p.buildings[building_name].rooms[room_name].min_air_exchange = min_air_exchange
    p.buildings[building_name].rooms[room_name].volume = volume
    p.buildings[building_name].rooms[room_name].higher_temp_room = higher_temp_room
    p.buildings[building_name].rooms[room_name].floor_area = floor_area
    p.buildings[building_name].rooms[room_name].internal_temperature = internal_temperature
    return redirect('/buildings')

@app.route('/remove_room/<building_name>/<room_name>', methods = ['POST'])
def remove_room(building_name,room_name):
    print("remove room", building_name, room_name)
    p.buildings[building_name].remove_room(room_name)
    return redirect('/buildings')

@app.route('/add_building_element/<building_name>/<room_name>', methods = ['POST'])
def add_building_element(building_name,room_name):
    print(request.form)
    building_element_name = request.form["building_element_name"].strip()
    if not building_element_name:
        return "Building element name cannot be empty", 400

    try:
        factor_data = request.form["heat_loss_factor"].strip('()').split(',')
        element_type = factor_data[0].strip(' "\'')
        heat_loss_factor = float(factor_data[1].strip())
        area = float(request.form["area"])
        element_data = request.form["element"].strip('()').split(',')
        element = element_data[0].strip(' "\'')
        element_transmittance = float(element_data[1].strip())
    except (ValueError, IndexError):
        return "Invalid building element data", 400

    p.buildings[building_name].rooms[room_name].building_elements.add_building_element(
        building_element_name,
        heat_loss_factor,
        element_type,
        area,
        element_transmittance,
        element)
    print("OK")
    return redirect("/buildings")

@app.route('/remove_building_element/<building_name>/<room_name>/<building_element_name>', methods = ['POST'])
def remove_building_element(building_name,room_name,building_element_name):
    p.buildings[building_name].rooms[room_name].building_elements.remove_building_element(building_element_name)
    return redirect("/buildings")

@app.teardown_request
def show_teardown(exception):
    try:
        time_str = str(datetime.datetime.now().replace(microsecond=0).isoformat()).replace(":", "-")
        copyfile("save.pkl", f"backup/save_backup_{time_str}.pkl")
    except (FileNotFoundError, OSError) as ex:
        print(f"Warning: Could not create backup: {ex}")

    try:
        save_object(p, "save.pkl")
    except Exception as ex:
        print(f"Error saving project data: {ex}")

@app.route("/chart/<building_name>", methods=['GET', 'POST'])
def build_plot(building_name):
    heating_months = [1,2,3,10,11,12]
    sampling_time = 0.5 #in hours

    # Get fuel price from POST data or use default
    fuel_price = float(request.form.get('fuel_price', 0.05649))  #€/kWh

    table = [
    ["Time","Temperature [°C]","Losses [W]", "Heating", "Energy consumption [kWh]", "Cumulative losses [kWh]"]]
    cumulative_losses = 0
    for i in range(2,ws.max_row+1):
        date = ws.cell(column=3,row=i).value
        date_object = datetime.datetime.strptime(date,"%Y-%m-%d %H:%M")
        month = date_object.month
        if month in heating_months:
            heating_on = True
        else:
            heating_on = False
        temperature = ws.cell(column=4,row=i).value
        if temperature == None:
            temperature = 0
        temperature = float(temperature)

        p.buildings[building_name].external_temperature = temperature
        losses = round(p.buildings[building_name].ventilation_and_transmission_losses())
        if heating_on:
            losses_kwh = losses*sampling_time/1000
        else:
            losses_kwh = 0
        cumulative_losses += losses_kwh
        table.append([date,temperature,losses,heating_on,round(losses_kwh,3),round(cumulative_losses,3)])

    heating_costs = fuel_price * cumulative_losses

    return render_template("chart.html", tabela=table, kumulativne_izgube=cumulative_losses, cena_goriva=fuel_price, stroski_ogrevanja=heating_costs)


def main():
    """Main function to run the Flask web server."""
    import os
    port = int(os.environ.get('PORT', 8000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    app.jinja_env.auto_reload = True
    app.config['TEMPLATES_AUTO_RELOAD'] = True
    app.run(port=port, host='0.0.0.0', debug=debug)


if __name__ == "__main__":
    main()
else:
    # When imported (e.g., by gui_app.py), disable debug features
    app.jinja_env.auto_reload = False
    app.config['TEMPLATES_AUTO_RELOAD'] = False