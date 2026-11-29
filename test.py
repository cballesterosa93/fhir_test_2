import json
from pathlib import Path
import sys
from datetime import datetime, timedelta

from fhir.resources.R4B.bundle import Bundle
from fhir.resources.R4B.condition import Condition
from fhir.resources.R4B.patient import Patient
from fhir.resources.R4B.reference import Reference

path_patient = Path(__file__).parent/"database/patient"
path_condition = Path(__file__).parent/"database/condition"
path_observation = Path(__file__).parent/"database/observation"
path_medication = Path(__file__).parent/"database/medication"

def check_patient(prontuario: str) -> Patient:
    """ Primeiro passo: encontrar o paciente no banco de dados"""

    query = path_patient/"patients_bundle.json"

    prontuario = "PR-" + prontuario.zfill(5)

    with open(query, "r") as lista:
        bundle = Bundle(**json.load(lista))
        if isinstance (bundle, Bundle):
            for entry in bundle.entry:
                if isinstance(entry.resource, Patient):
                    patient = entry.resource
                    if patient.identifier[0].value == prontuario:
                        if not patient.name[0].given:
                            print(f"Paciente encontrado: {patient.name[0].family}")
                            return patient.id
                        elif not patient.name[0].family:
                            print(f"Paciente encontrado: {patient.name[0].given[0]}")
                            return patient.id
                        else:
                            print(f"Paciente encontrado: {patient.name[0].given[0]} {patient.name[0].family}")
                            return patient.id
        else:
            raise TypeError("O arquivo JSON não é um Bundle válido.")
        return None


def check_pwhiv(patient_id: str) -> bool:
    """Segundo passo: verificar se o paciente possui o diagnóstico de HIV"""

    query = path_condition/"conditions_bundle.json"

    with open(query, "r") as lista:
        bundle = Bundle(**json.load(lista))
        for entry in bundle.entry:
            if not isinstance(entry.resource, Condition):
                continue
            if entry.resource.subject.reference == f"Patient/{patient_id}" and entry.resource.code.coding[0].code == "B20":
                return True
        return False

def check_cd4(patient_id: str):
    """Uma vez que o paciente é PVHA, verificar se ele possui exames de CD4"""

    query = path_observation/"observations_cd4_bundle.json"
    resultados = []

    with open(query, "r") as lista:
        bundle = Bundle(**json.load(lista))
        for entry in bundle.entry:
            if entry.resource.subject.reference == f"Patient/{patient_id}" and entry.resource.code.coding[0].code == "2060-9":
                resultados.append((entry.resource.valueQuantity.value, entry.resource.effectiveDateTime))
        return resultados if resultados else None


def check_hpp(patient_id: str):
    """Verificar a HPP do paciente para Neurotoxo e PCP"""

    query = path_condition/"conditions_bundle.json"

    with open(query, "r") as lista:
        bundle = Bundle(**json.load(lista))
        dict_hpp = {}
        for entry in bundle.entry:
            paciente = entry.resource.subject.reference
            if paciente == f"Patient/{patient_id}":
                if entry.resource.code.coding[0].code in ["B59", "B58.9"]:
                    diagnostico = entry.resource.code.coding[0].code
                    if entry.resource.clinicalStatus.coding[0].code == "active":
                        dict_hpp[diagnostico] = "ativo"
                    elif entry.resource.clinicalStatus.coding[0].code == "resolved":
                        dict_hpp[diagnostico] = "prévio"
        return dict_hpp if dict_hpp else None


if __name__ == "__main__":
    now = datetime.now()
    try:
        prontuario = sys.argv[1]
        patient = check_patient(prontuario)
        if not patient:
            print("Paciente não encontrado.")
        else:
            pwhiv = check_pwhiv(patient)
            if not pwhiv:
                print(f"O paciente não é PVHA.")
            else:
                cd4 = check_cd4(patient)
                print(f"O paciente é PVHA")
                if not cd4:
                    print("O paciente não possui exame de CD4.")
                else:
                    if len(cd4) < 2:
                        print(f"O paciente possui apenas um exame de CD4")
                    for item in cd4:
                        print(f"CD4 ({item[1]}): {item[0]} células/mm³")
                    if (now.date() - cd4[-1][1] >= timedelta(days=90)) and cd4[-1][0] > 200:
                        print("Último exame de CD4 há mais de 3 meses e maior que 200")
                print(f"{check_hpp(patient)}")
    except IndexError:
        print("Por favor, forneça um número de prontuário.")