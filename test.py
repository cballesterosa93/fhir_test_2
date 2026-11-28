import json
from pathlib import Path
import sys

from fhir.resources.R4B.bundle import Bundle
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
                        return patient
        else:
            raise TypeError("O arquivo JSON não é um Bundle válido.")
        return None


if __name__ == "__main__":
    try:
        prontuario = sys.argv[1]
        patient = check_patient(prontuario)
        if patient:
            print(f"Paciente encontrado: {patient.name[0].given[0]} {patient.name[0].family}")
        else:
            print("Paciente não encontrado.")
    except IndexError:
        print("Por favor, forneça um número de prontuário.")