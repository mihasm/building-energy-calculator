import pickle
from openpyxl import load_workbook

wb = load_workbook(filename = 'materiali.xlsx')
ws = wb['Sheet1']
#print(ws.max_row)

def save_object(obj,filename):
    with open(filename,"wb") as out:
        pickle.dump(obj, out,pickle.HIGHEST_PROTOCOL)

def load_object(filename):
    with open(filename,"rb") as out:
        return pickle.load(out)

class Materiali:
    def __init__(self):
        self.materiali = {}
        #populate types
        for i in range(2,ws.max_row+1):
            mat_type = ws.cell(row=i,column=1).value
            if not mat_type in self.materiali:
                self.materiali[mat_type] = {}

        #populate values
        for i in range(2,ws.max_row+1):
            mat_type = ws.cell(row=i,column=1).value
            name = ws.cell(row=i,column=2).value
            conductivity = ws.cell(row=i,column=3).value
            self.materiali[mat_type][name] = conductivity

m = Materiali()

class Element:
    def __init__(self,ime,vrsta=None,prehodnost=None):
        self.ime = ime
        self.vrsta = vrsta
        self.sloji=[]
        self.prehodnost = prehodnost
        self.prehodnost = self.prehodnost_preracun() #W/(m^2K)
        if prehodnost != None:
            self.lock = True
        else:
            self.lock = False

    def dodaj_sloj(self,ime_sloja,debelina,prevodnost):
        if not self.lock:
            self.sloji.append((ime_sloja,debelina,prevodnost))
            self.prehodnost_preracun()
        else:
            raise Exception("Ni mogoce dodajati slojev ze pripravljenim elementom")

    def odstrani_sloj(self,ime_sloja):
        i = 0
        for s in self.sloji:
            if s[0] == ime_sloja:
                break
            i += 1
        del self.sloji[i]
        self.prehodnost_preracun()


    def prehodnost_preracun(self):
        if self.vrsta == "predpripravljena":
            return self.prehodnost
        if self.vrsta == "stena" or self.vrsta == "strop" or self.vrsta == "tla":
            if self.vrsta == "stena":
                a = 0.17
            elif self.vrsta == "strop":
                a = 0.14
            elif self.vrsta == "tla":
                a = 0.21
            self.prestop = a
            b=a
            for material,debelina,prevodnost in self.sloji:
                b += debelina/prevodnost
            out = 1/b
            self.prehodnost = out
            return out
        else:
            raise Exception("Ni znana vrsta elementa: %s" % self.vrsta)

class Elementi:
    def __init__(self):
        self.elementi = {}

    def dodaj_element(self,ime,vrsta,prehodnost=None):
        if ime == "":
            raise Exception("Name cannot be empty")
        self.elementi[ime] = Element(ime,vrsta,prehodnost)

    def odstrani_element(self,ime):
        del self.elementi[ime]


class GradbeniElement:
    def __init__(self,ime,faktor_toplotnih_izgub,tip,povrsina,prehodnost,element):
        self.ime = ime
        self.tip = tip
        self.element = element
        self.faktor_toplotnih_izgub = faktor_toplotnih_izgub
        self.povrsina = povrsina
        self.prehodnost = prehodnost
        self.transmisijske_izgube = prehodnost*povrsina*faktor_toplotnih_izgub

class GradbeniElementi:
    def __init__(self):
        self.elementi = {}
    def dodaj_gradbeni_element(self,ime,fk,tip,Ak,material_prehodnost,material):
        if ime == "":
            raise Exception("Name cannot be empty")
        self.elementi[ime] = GradbeniElement(ime,fk,tip,Ak,material_prehodnost,material)

    def odstrani_gradbeni_element(self,ime):
        del self.elementi[ime]

class Prostor:
    def __init__(self,stavba,ime,minimalna_izmenjava_zraka, volumen, prostor_z_visjo_temperaturo,povrsina_tal,notranja_temperatura):
        self.notranja_temperatura = notranja_temperatura
        self.ime = ime
        self.stavba = stavba
        self.gradbeni_elementi = GradbeniElementi()
        self.volumen = volumen #m^3
        self.minimalna_izmenjava_zraka = minimalna_izmenjava_zraka #n^-1
        self.povrsina_tal = povrsina_tal #m^2
        self.prostor_z_visjo_temperaturo = prostor_z_visjo_temperaturo

    def temperaturna_razlika(self):
        return self.notranja_temperatura-self.stavba.zunanja_temperatura

    def transmisijske_izgube(self):
        sum_transmisijske = 0
        for n,g in self.gradbeni_elementi.elementi.items():
            sum_transmisijske+=g.transmisijske_izgube
        return sum_transmisijske*self.temperaturna_razlika()

    def ventilacijske_izgube(self):
        sum_ventilacijske = 0
        return 0.34*self.minimalna_izmenjava_zraka*self.volumen*self.temperaturna_razlika()

    def ventilacijske_in_transmisijske_izgube(self):
        if self.prostor_z_visjo_temperaturo:
            self.korekcijski_faktor = 1.6
        else:
            self.korekcijski_faktor = 1.0
        return (self.transmisijske_izgube()+self.ventilacijske_izgube())*self.korekcijski_faktor

    def grelna_kapaciteta(self):
        return self.povrsina_tal*self.stavba.toplotni_faktor

    def izgube(self):
        return self.ventilacijske_in_transmisijske_izgube() + self.grelna_kapaciteta()

class Stavba:
    def __init__(self,ime,toplotni_faktor, zunanja_temperatura):
        self.ime = ime
        self.toplotni_faktor = toplotni_faktor
        self.zunanja_temperatura = zunanja_temperatura
        self.prostori = {}

    def dodaj_prostor(self,ime, minimalna_izmenjava_zraka, volumen,prostor_z_visjo_temperaturo,povrsina_tal,notranja_temperatura):
        if ime == "":
            raise Exception("Name cannot be empty")
        p = Prostor(self,ime, minimalna_izmenjava_zraka, volumen,prostor_z_visjo_temperaturo,povrsina_tal,notranja_temperatura)
        self.prostori[ime] = p
        return p

    def odstrani_prostor(self,ime):
        del self.prostori[ime]

    def transmisijske_izgube(self):
        sum_transmisijske = 0
        for ime_prostora,prostor in self.prostori.items():
            sum_transmisijske += prostor.transmisijske_izgube()
        return sum_transmisijske

    def ventilacijske_izgube(self):
        sum_ventilacijske = 0
        for ime_prostora,prostor in self.prostori.items():
            sum_ventilacijske += prostor.ventilacijske_izgube()
        return sum_ventilacijske

    def izgube(self):
        sum_izgube = 0
        for ime_prostora,prostor in self.prostori.items():
            sum_izgube += prostor.izgube()
        return sum_izgube

    def ventilacijske_in_transmisijske_izgube(self):
        sum_izgube = 0
        for ime_prostora,prostor in self.prostori.items():
            sum_izgube += prostor.ventilacijske_in_transmisijske_izgube()
        return sum_izgube

    def povrsina(self):
        print("ok")
        sum_kvadratura = 0
        for ime_prostora,prostor in self.prostori.items():
            print("prostor:",ime_prostora)
            sum_kvadratura += prostor.povrsina_tal
        return sum_kvadratura

class Projekti:
    def __init__(self):
        self.stavbe = {}

    def dodaj_stavbo(self,ime,toplotni_faktor, zunanja_temperatura):
        if ime == "":
            raise Exception("Name cannot be empty")
        s = Stavba(ime,toplotni_faktor, zunanja_temperatura)
        self.stavbe[ime] = s
        return s
    def odstrani_stavbo(self,ime):
        del self.stavbe[ime]

e = Elementi()
"""
e.dodaj_element("zunanji zid","predpripravljena",0.472)
e.dodaj_element("notranji zid","predpripravljena",1.54)
e.dodaj_element("tla na zemljo","predpripravljena",0.672)
e.dodaj_element("strop in tla med etazami","predpripravljena",0.63)
e.dodaj_element("strop proti strehi","predpripravljena",0.185)
e.dodaj_element("zunanja okna","predpripravljena",2.1)
e.dodaj_element("zunanja vrata","predpripravljena",2.5)
e.dodaj_element("notranja vrata","predpripravljena",2)
e.dodaj_element("strop proti neogrevanem podstresju","predpripravljena",0.185)
e.dodaj_element("strop proti neogrevano kletjo","predpripravljena",0.63)
e.dodaj_element("stena proti terenu","predpripravljena",1.05)
e.dodaj_element("zunanja stena kletne etaze","predpripravljena",1.68)
e.dodaj_element("lesena stena",vrsta="stena")
"""
#e.elementi["lesena stena"].dodaj_sloj("les",2.0,1.0)
#print(e.elementi)


faktorji_toplotnih_izgub = {
    "neposredno v okolico" : {
        "toplotni mostovi izolirani" : 1.0,
        "toplotni mostovi neizolirani" : 1.4,
        "okna in vrata" : 1.0
    },
    "skozi ogrevan prostor" : {
        "toplotni mostovi izolirani" : 0.15, #originalno so bili tu zaradi nekega razloga 0.8
        "toplotni mostovi neizolirani" : 1.12
    },
    "skozi tla" : {
        "toplotni mostovi izolirani" : 0.3,
        "toplotni mostovi neizolirani" : 0.42
    },
    "skozi podstresje": {
        "toplotni mostovi izolirani" : 0.9,
        "toplotni mostovi neizolirani" : 1.26
    },
    "skozi dvignjena tla" : {
        "toplotni mostovi izolirani" : 0.9,
        "toplotni mostovi neizolirani" : 1.26
    },
    "skozi sosednjo stavbo" : {
        "toplotni mostovi izolirani" : 0.5,
        "toplotni mostovi neizolirani" : 0.7
    },
    "skozi sosednje stanovanje" : {
        "toplotni mostovi izolirani" : 0.3,
        "toplotni mostovi neizolirani" : 0.42
    }
}

faktorji_toplotnih_izgub_seznam = {}
for vrsta, variante in faktorji_toplotnih_izgub.items():
    for varianta,vrednost in variante.items():
        faktorji_toplotnih_izgub_seznam[vrsta+" / "+varianta] = vrednost


"""
p = Projekti()
stavba = p.dodaj_stavbo("stavba",13,-13,20)
spalnica = stavba.dodaj_prostor("spalnica",0.5,30.2,False,13.75)
spalnica.gradbeni_elementi.dodaj_gradbeni_element("zunanja stena",faktorji_toplotnih_izgub["neposredno v okolico"]["toplotni mostovi izolirani"],"",11,e.elementi["zunanji zid"].prehodnost,"")
spalnica.gradbeni_elementi.dodaj_gradbeni_element("notranje stene",faktorji_toplotnih_izgub["skozi ogrevan prostor"]["toplotni mostovi izolirani"],"",7.5,e.elementi["notranji zid"].prehodnost,"")
spalnica.gradbeni_elementi.dodaj_gradbeni_element("tla (v zemljo)",0,"",0,e.elementi["tla na zemljo"].prehodnost,"")
spalnica.gradbeni_elementi.dodaj_gradbeni_element("strop in tla med et",0,"",0,e.elementi["strop in tla med etazami"].prehodnost,"")
spalnica.gradbeni_elementi.dodaj_gradbeni_element("strop (podstresje)",faktorji_toplotnih_izgub["skozi podstresje"]["toplotni mostovi neizolirani"],"",15.48,e.elementi["strop proti strehi"].prehodnost,"")
spalnica.gradbeni_elementi.dodaj_gradbeni_element("okna",faktorji_toplotnih_izgub["neposredno v okolico"]["okna in vrata"],"",1.4,e.elementi["zunanja okna"].prehodnost,"")
spalnica.gradbeni_elementi.dodaj_gradbeni_element("zunanja vrata",0,"",0,e.elementi["zunanja vrata"].prehodnost,"")
spalnica.gradbeni_elementi.dodaj_gradbeni_element("garažna vrata",0,"",0,e.elementi["notranja vrata"].prehodnost,"")
spalnica.gradbeni_elementi.dodaj_gradbeni_element("notranja vrata",faktorji_toplotnih_izgub["skozi ogrevan prostor"]["toplotni mostovi neizolirani"],"",1.68,e.elementi["notranja vrata"].prehodnost,"")
#print(stavba.prostori["spalnica"].izgube())
print(stavba.izgube())
"""
