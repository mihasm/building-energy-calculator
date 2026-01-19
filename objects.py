import pickle
from openpyxl import load_workbook

wb = load_workbook(filename = 'materiali_translated.xlsx')
ws = wb['Sheet']
#print(ws.max_row)

def save_object(obj,filename):
    with open(filename,"wb") as out:
        pickle.dump(obj, out,pickle.HIGHEST_PROTOCOL)

def load_object(filename):
    with open(filename,"rb") as out:
        return pickle.load(out)

class Materials:
    def __init__(self):
        self.materials = {}
        # Translation mapping for material categories
        self.category_translations = {
            "malta": "mortar",
            "naravni kamen in zemlja": "natural stone and earth",
            "polnila": "fillers",
            "betoni": "concretes",
            "opeke": "bricks",
            "les": "wood",
            "izolacije": "insulations",
            "Toplotna izolacija": "thermal insulation",
            "metali": "metals",
            "steklo": "glass",
            "sintetični materiali": "synthetic materials",
            "barve": "paints",
            "plošče": "boards",
            "bitumen in asfalt": "bitumen and asphalt",
            "materiali za obloge": "cladding materials",
            "talne obloge": "floor coverings",
            "zidovi": "walls",
            "zrak": "air"
        }

        #populate types
        for i in range(2,ws.max_row+1):
            mat_type = ws.cell(row=i,column=1).value
            if mat_type:
                # Translate category name to English
                english_type = self.category_translations.get(mat_type, mat_type)
                if not english_type in self.materials:
                    self.materials[english_type] = {}

        #populate values
        for i in range(2,ws.max_row+1):
            mat_type = ws.cell(row=i,column=1).value
            name = ws.cell(row=i,column=2).value
            conductivity = ws.cell(row=i,column=3).value
            if mat_type and name and conductivity is not None:
                # Translate category name to English
                english_type = self.category_translations.get(mat_type, mat_type)
                self.materials[english_type][name] = conductivity

m = Materials()

class Element:
    def __init__(self,name,type=None,transmittance=None):
        self.name = name
        self.type = type
        self.layers=[]
        self.transmittance = transmittance
        self.transmittance = self.calculate_transmittance() #W/(m^2K)
        if transmittance != None:
            self.lock = True
        else:
            self.lock = False

    def add_layer(self,layer_name,thickness,conductivity):
        if not self.lock:
            self.layers.append((layer_name,thickness,conductivity))
            self.calculate_transmittance()
        else:
            raise Exception("Cannot add layers to pre-configured elements")

    def remove_layer(self,layer_name):
        i = 0
        for s in self.layers:
            if s[0] == layer_name:
                break
            i += 1
        del self.layers[i]
        self.calculate_transmittance()


    def calculate_transmittance(self):
        if self.type == "pre-configured":
            return self.transmittance
        if self.type == "wall" or self.type == "ceiling" or self.type == "floor":
            if self.type == "wall":
                a = 0.17
            elif self.type == "ceiling":
                a = 0.14
            elif self.type == "floor":
                a = 0.21
            self.thermal_resistance = a
            b=a
            for material,thickness,conductivity in self.layers:
                b += thickness/conductivity
            out = 1/b
            self.transmittance = out
            return out
        else:
            raise Exception("Unknown element type: %s" % self.type)

class Elements:
    def __init__(self):
        self.elements = {}

    def add_element(self,name,type,transmittance=None):
        if name == "":
            raise Exception("Name cannot be empty")
        self.elements[name] = Element(name,type,transmittance)

    def remove_element(self,name):
        del self.elements[name]


class BuildingElement:
    def __init__(self,name,heat_loss_factor,type,area,transmittance,element):
        self.name = name
        self.type = type
        self.element = element
        self.heat_loss_factor = heat_loss_factor
        self.area = area
        self.transmittance = transmittance
        self.transmission_losses = transmittance*area*heat_loss_factor

class BuildingElements:
    def __init__(self):
        self.elements = {}
    def add_building_element(self,name,hlf,type,area,material_transmittance,material):
        if name == "":
            raise Exception("Name cannot be empty")
        self.elements[name] = BuildingElement(name,hlf,type,area,material_transmittance,material)

    def remove_building_element(self,name):
        del self.elements[name]

class Room:
    def __init__(self,building,name,min_air_exchange, volume, higher_temp_room,floor_area,internal_temperature):
        self.internal_temperature = internal_temperature
        self.name = name
        self.building = building
        self.building_elements = BuildingElements()
        self.volume = volume #m^3
        self.min_air_exchange = min_air_exchange #n^-1
        self.floor_area = floor_area #m^2
        self.higher_temp_room = higher_temp_room

    def temperature_difference(self):
        return self.internal_temperature-self.building.external_temperature

    def transmission_losses(self):
        sum_transmission = 0
        for n,g in self.building_elements.elements.items():
            sum_transmission+=g.transmission_losses
        return sum_transmission*self.temperature_difference()

    def ventilation_losses(self):
        sum_ventilation = 0
        return 0.34*self.min_air_exchange*self.volume*self.temperature_difference()

    def ventilation_and_transmission_losses(self):
        if self.higher_temp_room:
            self.correction_factor = 1.6
        else:
            self.correction_factor = 1.0
        return (self.transmission_losses()+self.ventilation_losses())*self.correction_factor

    def heating_capacity(self):
        return self.floor_area*self.building.thermal_factor

    def losses(self):
        return self.ventilation_and_transmission_losses() + self.heating_capacity()

class Building:
    def __init__(self,name,thermal_factor, external_temperature):
        self.name = name
        self.thermal_factor = thermal_factor
        self.external_temperature = external_temperature
        self.rooms = {}

    def add_room(self,name, min_air_exchange, volume,higher_temp_room,floor_area,internal_temperature):
        if name == "":
            raise Exception("Name cannot be empty")
        r = Room(self,name, min_air_exchange, volume,higher_temp_room,floor_area,internal_temperature)
        self.rooms[name] = r
        return r

    def remove_room(self,name):
        del self.rooms[name]

    def transmission_losses(self):
        sum_transmission = 0
        for room_name,room in self.rooms.items():
            sum_transmission += room.transmission_losses()
        return sum_transmission

    def ventilation_losses(self):
        sum_ventilation = 0
        for room_name,room in self.rooms.items():
            sum_ventilation += room.ventilation_losses()
        return sum_ventilation

    def losses(self):
        sum_losses = 0
        for room_name,room in self.rooms.items():
            sum_losses += room.losses()
        return sum_losses

    def ventilation_and_transmission_losses(self):
        sum_losses = 0
        for room_name,room in self.rooms.items():
            sum_losses += room.ventilation_and_transmission_losses()
        return sum_losses

    def area(self):
        print("ok")
        sum_area = 0
        for room_name,room in self.rooms.items():
            print("room:",room_name)
            sum_area += room.floor_area
        return sum_area

class Projects:
    def __init__(self):
        self.buildings = {}

    def add_building(self,name,thermal_factor, external_temperature):
        if name == "":
            raise Exception("Name cannot be empty")
        b = Building(name,thermal_factor, external_temperature)
        self.buildings[name] = b
        return b
    def remove_building(self,name):
        del self.buildings[name]

e = Elements()
"""
# Example code commented out - using old Slovenian class names
# e.add_element("external wall","pre-configured",0.472)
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


heat_loss_factors = {
    "directly to environment" : {
        "thermal bridges insulated" : 1.0,
        "thermal bridges uninsulated" : 1.4,
        "windows and doors" : 1.0
    },
    "through heated space" : {
        "thermal bridges insulated" : 0.15, #originally were 0.8 for some reason
        "thermal bridges uninsulated" : 1.12
    },
    "through floors" : {
        "thermal bridges insulated" : 0.3,
        "thermal bridges uninsulated" : 0.42
    },
    "through attic": {
        "thermal bridges insulated" : 0.9,
        "thermal bridges uninsulated" : 1.26
    },
    "through raised floors" : {
        "thermal bridges insulated" : 0.9,
        "thermal bridges uninsulated" : 1.26
    },
    "through adjacent building" : {
        "thermal bridges insulated" : 0.5,
        "thermal bridges uninsulated" : 0.7
    },
    "through adjacent apartment" : {
        "thermal bridges insulated" : 0.3,
        "thermal bridges uninsulated" : 0.42
    }
}

heat_loss_factors_list = {}
for type, variants in heat_loss_factors.items():
    for variant,value in variants.items():
        heat_loss_factors_list[type+" / "+variant] = value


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
