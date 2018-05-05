from flask import Flask, render_template
from flask import request, redirect, send_from_directory
from objects import e,m, load_object,save_object, faktorji_toplotnih_izgub_seznam, Projekti
from flask import g
from shutil import copyfile
from openpyxl import load_workbook
import datetime
import os
import io
import matplotlib.pyplot as plt
import base64
import numpy as np

wb = load_workbook(filename = 'file.xlsx')
ws = wb['Sheet']


if not os.path.exists("backup"):
    os.makedirs("backup")

app = Flask(__name__,static_url_path='')

try:
    p = load_object("save.pkl")
    print("loaded")
except:
    p = Projekti()
    p.e = e

@app.route("/elementi")
def elementi():
    return render_template('elementi.html',elementi=p.e.elementi, materiali=m.materiali)

@app.route("/dodaj_sloj/<ime_elementa>",methods = ["POST"])
def dodaj_sloj(ime_elementa):
    material = request.form["material"]
    tip_materiala = material.split("|")[0]
    ime_materiala = material.split("|")[1]
    debelina = float(request.form["debelina"])
    prevodnost = m.materiali[tip_materiala][ime_materiala]
    try:
        p.e.elementi[ime_elementa].dodaj_sloj(ime_materiala,debelina,prevodnost)
    except Exception as f:
        if "Ni mogoce dodajati slojev" in str(f):
            return "Ni mogoče dodajati slojev že obstoječim elementom"
        else:
            raise
    print (p.e.elementi[ime_elementa].sloji)
    print(p.e.elementi[ime_elementa].prehodnost)
    return redirect("/elementi")

@app.route('/odstrani_sloj/<ime_elementa>/<ime_sloja>', methods = ["POST"])
def odstrani_sloj(ime_elementa,ime_sloja):
    p.e.elementi[ime_elementa].odstrani_sloj(ime_sloja)
    return redirect("/elementi")

@app.route('/dodaj_element', methods = ['POST'])
def dodaj_element():
    ime_elementa = request.form["ime_elementa"]
    vrsta = request.form["vrsta"]
    p.e.dodaj_element(ime_elementa,vrsta)
    return redirect('/elementi')

@app.route("/odstrani_element/<ime_elementa>",methods=["POST"])
def odstrani_element(ime_elementa):
    p.e.odstrani_element(ime_elementa)
    return redirect("/elementi")

@app.route("/")
def stavbe():
    return render_template('stavbe.html', projekti=p.stavbe, faktorji_toplotnih_izgub_seznam=faktorji_toplotnih_izgub_seznam, elementi=p.e.elementi)

@app.route("/static/<path:path>")
def return_static(path):
    return send_from_directory('static', path)

@app.route('/odstrani_stavbo', methods = ['POST'])
def odstrani_stavbo():
    ime_stavbe = request.form["odstrani_stavbo_button"]
    p.odstrani_stavbo(ime_stavbe)
    return redirect('/')

@app.route('/dodaj_stavbo', methods = ['POST'])
def dodaj_stavbo():
    ime_stavbe = request.form["ime_stavbe"]
    toplotni_faktor = float(request.form["toplotni_faktor"])
    zunanja_temperatura = float(request.form["zunanja_temperatura"])
    p.dodaj_stavbo(ime_stavbe,toplotni_faktor,zunanja_temperatura)
    return redirect('/')

@app.route('/spremeni_podatke_stavbe', methods = ['POST'])
def spremeni_podatke_stavbe():
    print(request)
    ime_stavbe = request.form["ime_stavbe"]
    toplotni_faktor = float(request.form["toplotni_faktor"])
    zunanja_temperatura = float(request.form["zunanja_temperatura"])
    p.stavbe[ime_stavbe].toplotni_faktor = toplotni_faktor
    p.stavbe[ime_stavbe].zunanja_temperatura = zunanja_temperatura
    #p.dodaj_stavbo(ime_stavbe,toplotni_faktor)
    return redirect('/')

@app.route('/dodaj_prostor/<ime_stavbe>', methods = ['POST'])
def dodaj_prostor(ime_stavbe):
    print("dodaj prostor", ime_stavbe)
    ime_prostora = request.form["ime_prostora"]
    minimalna_izmenjava_zraka = float(request.form["minimalna_izmenjava_zraka"])
    volumen = float(eval(request.form["volumen"]))
    if "prostor_z_visjo_temperaturo" in request.form:
        prostor_z_visjo_temperaturo = True
    else:
        prostor_z_visjo_temperaturo = False
    povrsina_tal = float(eval(request.form["povrsina_tal"]))
    notranja_temperatura = float(eval(request.form["notranja_temperatura"]))
    #print(ime_prostora,minimalna_izmenjava_zraka,volumen,prostor_z_visjo_temperaturo,povrsina_tal)
    p.stavbe[ime_stavbe].dodaj_prostor(
        ime_prostora,minimalna_izmenjava_zraka,volumen,prostor_z_visjo_temperaturo,povrsina_tal,notranja_temperatura)
    return redirect('/')

@app.route('/spremeni_podatke_prostora/<ime_stavbe>/<ime_prostora>', methods = ['POST'])
def spremeni_podatke_prostora(ime_stavbe,ime_prostora):
    print("spremeni_podatke_prostora", ime_stavbe, ime_prostora)
    #ime_prostora = request.form["ime_prostora"]
    minimalna_izmenjava_zraka = float(request.form["minimalna_izmenjava_zraka"])
    volumen = float(request.form["volumen"])
    if "prostor_z_visjo_temperaturo" in request.form:
        prostor_z_visjo_temperaturo = True
    else:
        prostor_z_visjo_temperaturo = False
    povrsina_tal = float(request.form["povrsina_tal"])
    notranja_temperatura = float(eval(request.form["notranja_temperatura"]))
    print(ime_prostora,minimalna_izmenjava_zraka,volumen,prostor_z_visjo_temperaturo,povrsina_tal)
    p.stavbe[ime_stavbe].prostori[ime_prostora].minimalna_izmenjava_zraka = minimalna_izmenjava_zraka
    p.stavbe[ime_stavbe].prostori[ime_prostora].volumen = volumen
    p.stavbe[ime_stavbe].prostori[ime_prostora].prostor_z_visjo_temperaturo = prostor_z_visjo_temperaturo
    p.stavbe[ime_stavbe].prostori[ime_prostora].povrsina_tal = povrsina_tal
    p.stavbe[ime_stavbe].prostori[ime_prostora].notranja_temperatura = notranja_temperatura
    return redirect('/')

@app.route('/odstrani_prostor/<ime_stavbe>/<ime_prostora>', methods = ['POST'])
def odstrani_prostor(ime_stavbe,ime_prostora):
    print("odstrani prostor", ime_stavbe, ime_prostora)
    p.stavbe[ime_stavbe].odstrani_prostor(ime_prostora)
    return redirect('/')

@app.route('/dodaj_gradbeni_element/<ime_stavbe>/<ime_prostora>', methods = ['POST'])
def dodaj_gradbeni_element(ime_stavbe,ime_prostora):
    print(request.form)
    ime_gradbenega_elementa = request.form["ime_gradbenega_elementa"]
    tip = eval(request.form["faktor_toplotnih_izgub"])[0]
    faktor_toplotnih_izgub = float(eval(request.form["faktor_toplotnih_izgub"])[1])
    povrsina = float(eval(request.form["povrsina"]))
    element = eval(request.form["element"])[0]
    element_prehodnost = float(eval(request.form["element"])[1])
    p.stavbe[ime_stavbe].prostori[ime_prostora].gradbeni_elementi.dodaj_gradbeni_element(
        ime_gradbenega_elementa,
        faktor_toplotnih_izgub,
        tip,
        povrsina,
        element_prehodnost,
        element)
    print("OK")
    return redirect("/")

@app.route('/odstrani_gradbeni_element/<ime_stavbe>/<ime_prostora>/<ime_gradbenega_elementa>', methods = ['POST'])
def odstrani_gradbeni_element(ime_stavbe,ime_prostora,ime_gradbenega_elementa):
    p.stavbe[ime_stavbe].prostori[ime_prostora].gradbeni_elementi.odstrani_gradbeni_element(ime_gradbenega_elementa)
    return redirect("/")

@app.teardown_request
def show_teardown(exception):
    time_str = str(datetime.datetime.now().replace(microsecond=0).isoformat()).replace(":","-")
    try:
    	copyfile("save.pkl","backup/save_backup_%s.pkl" % time_str)
    except FileNotFoundError:
    	pass
    save_object(p,"save.pkl")

@app.route("/chart/<ime_stavbe>")
def build_plot(ime_stavbe):
    ogrevalni_meseci = [1,2,3,10,11,12]
    sampling_time = 0.5 #v urah

    y = []
    x = []
    my_xticks = []
    tabela = [
    ["Čas","Temperatura [°C]","Izgube [W]", "Ogrevanje", "Poraba energije [kWh]", "Kumulativne izgube [kWh]"]]
    kumulativne_izgube = 0
    for i in range(2,ws.max_row+1):
        date = ws.cell(column=3,row=i).value
        date_object = datetime.datetime.strptime(date,"%Y-%m-%d %H:%M")
        month = date_object.month
        if month in ogrevalni_meseci:
            ogrevanje_prizgano = True
        else:
            ogrevanje_prizgano = False
        temperatura = ws.cell(column=4,row=i).value
        if temperatura == None:
            temperatura = 0
        temperatura = float(temperatura)
        x.append(date)
        my_xticks.append(date.split(" ")[0])
        y.append(temperatura)
        
        p.stavbe[ime_stavbe].zunanja_temperatura = temperatura
        izgube = round(p.stavbe[ime_stavbe].ventilacijske_in_transmisijske_izgube())
        if ogrevanje_prizgano:
            izgube_kwh = izgube*sampling_time/1000
        else:
            izgube_kwh = 0
        kumulativne_izgube += izgube_kwh
        tabela.append([date,temperatura,izgube,ogrevanje_prizgano,round(izgube_kwh,3),round(kumulativne_izgube,3)])


    cena_goriva = 0.05649 #€/kWh
    stroski_ogrevanja = cena_goriva * kumulativne_izgube

    plt.plot(x,y,linewidth=0.5)
    plt.xticks(x[::24*2*30], my_xticks[::24*2*30])
    plt.xticks(rotation=30,ha="right")
    fig = plt.gcf()
    fig.subplots_adjust(bottom=0.2)
    fig.set_size_inches(10, 4)

    plt.ylabel("temperatura [°C]")
    plt.title("Temperatura (Cerklje)")

    img = io.BytesIO()
    plt.savefig(img, format='png')
    img.seek(0)

    image_temperatura = base64.b64encode(img.getvalue()).decode()

    return render_template("chart.html",image_temperatura=image_temperatura, tabela=tabela, kumulativne_izgube=kumulativne_izgube, cena_goriva=cena_goriva, stroski_ogrevanja=stroski_ogrevanja)


if __name__ == "__main__":
    app.jinja_env.auto_reload = True
    app.config['TEMPLATES_AUTO_RELOAD'] = True
    app.run(port=80, host='0.0.0.0', debug=True)