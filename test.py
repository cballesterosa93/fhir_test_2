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

# PCP e NTX, respectivamente
DX_PFX = ["B59", "B58.2"]

def check_patient(prontuario: str) -> str:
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

def check_cd4(patient_id: str) -> tuple:
    """Retorna o último exame de CD4 e sua data, ou None, na ausência de dosagens"""

    query = path_observation/"observations_cd4_bundle.json"
    resultados = []

    with open(query, "r") as lista:
        bundle = Bundle(**json.load(lista))
        for entry in bundle.entry:
            if entry.resource.subject.reference == f"Patient/{patient_id}" and entry.resource.code.coding[0].code == "2060-9":
                data_exame = entry.resource.effectiveDateTime
                valor = entry.resource.valueQuantity.value
                resultados.append((valor, data_exame))
        print(f"Quantidade de exames de CD4 encontrada: {len(resultados)}")
        return resultados[-1] if resultados else None


def check_hpp(patient_id: str) -> dict:
    """Entrega um dicionário com todos os CIDs e status (ativo, prévio) de doenças de interesse"""

    query = path_condition/"conditions_bundle.json"

    with open(query, "r") as lista:
        bundle = Bundle(**json.load(lista))
        dict_hpp = {}
        for entry in bundle.entry:
            paciente = entry.resource.subject.reference
            if paciente == f"Patient/{patient_id}":
                # HIV já checado em check_pwhiv. Essa função não é chamada se
                # o paciente não for PVHA
                if entry.resource.code.coding[0].code == "B20":
                    continue
                if entry.resource.code.coding[0].code in DX_PFX:
                    diagnostico = entry.resource.code.coding[0].code
                    if entry.resource.clinicalStatus.coding[0].code == "active":
                        dict_hpp[diagnostico] = "ativo"
                    elif entry.resource.clinicalStatus.coding[0].code == "resolved":
                        dict_hpp[diagnostico] = "prévio"
        if not dict_hpp:
            print("Sem HPP para NTX ou PCP, sem infecção ativa por ambos")
        return dict_hpp if dict_hpp else None


def sugerir_pfx(id: str,
                last_cd4: tuple | None = None,
                hpp_io: dict | None = None):
    
    # Diagnóstico recente, sem HPP para IOs. Indicada profilaxia para ambas
    if not last_cd4 and not hpp_io:
        print("O paciente não possui exames de CD4 nem HPP para NTX ou PCP." +
              "Considere profilaxia primária para ambas")
        
    # Diagnóstico recente, IOs prévia ou ativa. Indicada PFX 2ária ou tratamento
    elif not last_cd4:
        # Ausência de IOs na HPP indica profilaxia primária
        if "B59" not in hpp_io:
            print("Considere profilaxia primária para PCP")
        if "B58.2" not in hpp_io:
            print("Considere profilaxia primária para NTX")

        # Diferenciar infecção ativa de infecção prévia
        for item in hpp_io:
            if item == "B59":
                if hpp_io[item] == "ativo":
                    print("PCP ativa. Tratamento indicado.")
                else:
                    print("Profilaxia secundária indicada para PCP")
            elif item == "B58.2":
                if hpp_io[item] == "ativo":
                    print("NTX ativa. Tratamento indicado")
                else:
                    print("Profilaxia secundária indicada para NTX")
            

    # Profilaxia de PCP indicada, profilaxia de NTX não indicada
    elif last_cd4[0] <= 200 and last_cd4[0] > 100:
        # Ausência de IOs na HPP indica profilaxia primária
        if "B59" not in hpp_io:
            print("Profilaxia primária para PCP indicada")
        # Diferenciar infecção ativa de infecção prévia
        for item in hpp_io:
            if item == "B59":
                if hpp_io[item] == "ativo":
                    print("PCP ativa. Tratamento indicado")
                else:
                    print("Profilaxia secundária para PCP indicada")

    # Profilaxia de PCP e de NTX indicadas
    elif last_cd4[0] <= 100:
        # Ausência de IOs na HPP indica profilaxia primária
        if "B59" not in hpp_io:
            print("Profilaxia primária para PCP indicada")
        if "B58.2" not in hpp_io:
            print("Profilaxia primária para NTX indicada")

        # Diferenciar infecção ativa de infecção prévia
        for item in hpp_io:
            if item == "B59":
                if hpp_io[item] == "ativo":
                    print("PCP ativa. Tratamento indicado")
                else:
                    print("Profilaxia secundária para PCP indicada")
            if item == "B58.2":
                if hpp_io[item] == "ativo":
                    print("NTX ativa. Tratamento indicado")
                else:
                    print("Profilaxia secundária para NTX indicada")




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
                last_cd4 = check_cd4(patient)
                hpp = check_hpp(patient)
                if not last_cd4:
                    print("O paciente não possui exame de CD4.")
                    sugerir_pfx(patient, last_cd4, hpp)
                else:
                    print(f"CD4 ({last_cd4[1]}): {last_cd4[0]} células/mm³")
                    if (now.date() - last_cd4[1] >= timedelta(days=90)) and last_cd4[0] > 200:
                        print("Último exame de CD4 há mais de 3 meses e maior que 200" +
                              "Recomendado cessar profilaxias")
                    else:
                        sugerir_pfx(patient, last_cd4, hpp)
    except IndexError:
        print("Por favor, forneça um número de prontuário.")