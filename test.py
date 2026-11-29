import json
from pathlib import Path
import sys
import time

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

if __name__ == "__main__":
    try:
        prontuario = sys.argv[1]
        patient = check_patient(prontuario)
        if patient:
            pwhiv = check_pwhiv(patient)
            if pwhiv:
                cd4 = check_cd4(patient)
                print(f"O paciente é PVHA")
                if cd4 is not None:
                    for item in cd4:
                        print(f"Exame de CD4 realizado em {item[1]}: {item[0]} células/mm³")
                else:
                    print("O paciente não possui exame de CD4.")
            else:
                print(f"O paciente não é PVHA")
        else:
            print("Paciente não encontrado.")
    except IndexError:
        print("Por favor, forneça um número de prontuário.")