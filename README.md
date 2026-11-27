# MÓDULO DE SUPORTE À DECISÃO CLÍNICA: CHECAGEM DE PROFILAXIAS NO PACIENTE VIVENDO COM HIV

## Contexto:

A infecção pelo HIV gera, na ausência de tratamento, a deterioração do sistema imune, através da depleção da população de linfócitos T-CD4+, responsáveis pela resposta imune celular, e que são destruídos no ciclo de replicação do vírus. A medicação antirretroviral garante a supressão virológica, permitindo ao organismo reconstituir a população de linfócitos faltante. Entretanto, a depender de fatores intrínsecos do paciente, tais como idade e nível de supressão imunológica quando do início do tratamento, tal reconstrução pode se demorar por meses, anos, ou ocorrer de forma incompleta. Ademais, determinantes socioeconômicos podem comprometer a adesão ao tratamento, mantendo o paciente frequentemente em imunossupressão.

Antes do advento da terapia antirretroviral, já se fazia uso de antimicrobianos como profilaxia para infecções oportunistas. Essa pode ser primária (prevenir o primeiro episódio da doença) ou secundária (prevenir a recorrência da doença após seu tratamento, até a reconstituição imune). Os esquemas profiláticos variam pouco entre os guias nacionais e internacionais. As diretrizes utilizadas por nossa instituição são as que constam no Protocolo Clínico de Diretrizes Terapêuticas para o HIV, cuja última edição data de 2024. Algumas escolhas, entretanto, diferem desta publicação, a saber:

I. Para a profilaxia secundária tanto da pneumocistose quanto da neurotoxoplasmose, prefere-se o esquema dito 'secundário', com a combinação sulfametoxazol e trimetoprim. A menor quantidade de comprimidos e a maior tolerância a efeitos colaterais tornam a medicação mais favorecida em nosso arsenal terapêutico;

II. Apesar de formalmente indicada, não costumamos iniciar profilaxia para micobacterioses, visto que a reconstituição imune ultrapassa a marca de 50 células/mm³ muito rapidamente com os esquemas terapêuticos mais modernos.

Ressalte-se também o tratamento da infecção latente pelo _Mycobacterium tuberculosis_, normalmente prescrita mediante a investigação clinicolaboratorial, mas preconizada a pacientes com CD4 abaixo de 350 células/mm³, independente do quadro clínico.

Apesar de simples, tais diretrizes encontram verdadeiros obstáculos operacionais no cotidiano em uma enfermaria. A péssima usabilidade dos sistemas de prontuários eletrônicos multiplica a possibilidades de erros os esquecimentos nas prescrições. A população internada em nossa instituição não raro apresenta coinfecções que demandam tratamentos com fármacos extremamente tóxicos, ocasionalmente justificando a retirada de medicações profiláticas, numa tentativa de aliviar os paraefeitos de outras medicações e impedir a interrupção do tratamento de doenças ativas. Esse contexto clínico, frequentemente mutável, somado a uma interface mal desenhada para os fluxos de trabalho da instituição, pode induzir lacunas na prescrição das profilaxias, ou em seu retorno após melhora de condições clínicas previamente proibitivas.

Com isso, buscamos experimentar soluções integradas ao prontuário eletrônico, como um módulo de HIV que reúna os protocolos institucionais em seu backend, buscando criar atalhos para decisões clínicas e evitando sobrecarga cognitiva na tomada de decisões. Acreditamos que o cuidado à saúde envolve decisões complexas em cenários de muita incerteza, e toda possibilidade de facilitar decisões clínicas e sua operacionalização deve sempre ser buscado.

## Produto:

Este é nosso segundo teste com dados clínicos em TI. O presente módulo configura um esboço do que um backend construído especificamente para o perfil de uma instituição pode oferecer a seus trabalhadores. Para simplificar seus testes, limitar-nos-emos apenas à profilaxia, primária e secundária, para neurotoxoplasmose e pneumocistose, e para o tratamento da infecção latente pelo _M. tuberculosis_; também são essas as situações mais correntes em nossa enfermaria. Os demais esquemas profiláticos possuem mais pormenores, que deverão ser abordados posteriormente, após o projeto alcançar maior robustez.

A partir do número de prontuário de um paciente, o programa buscará, nesta ordem:

I. A existência do diagnóstico ativo de infecção pelo HIV;
II. Confirmando-se o diagnóstico, busca-se os diagnósticos ativos para tuberculose, neurotoxoplasmose e pneumocistose
III. Diagnósticos ativos de qualquer uma dessas afecções são descartados das recomendações de profilaxia. Diagnósticos prévios ativam a recomendação de profilaxia secundária, ao passo que a ausência de qualquer diagnóstico, presente ou não, de alguma dessas afecções ativa o alerta para profilaxia primária
IV. Definida a indicação de profilaxia, busca-se a conformidade com a prescrição. Caso não se tenha prescrito a medicação recomendada pelas diretrizes (no presente dia ou no dia anterior, cuja prescrição costuma ser copiada e ajustada), há um alerta de não conformidade, o qual oferece uma prescrição automatizada para a profilaxia faltante

## Recursos utilizados:

O presente módulo é feito em Python, com a biblioteca fhir.resources, criada a partir do Pydantic, que utiliza o modelo FHIR (Fast Health Interoperability Resources), uma das opções para normalização de dados em saúde. Com ela, é possível parsear dados, transferi-los para JSON e/ou validá-los internamente.

O banco de dados consiste numa pasta local para cada dado FHIR:

I. 'Patient': consta os dados civis, demográficos e institucionais do paciente;
II. 'Condition': diagnósticos, ativos ou não;
III. 'Observation': achados clínicos, laboratoriais e de imagem;
IV. 'Medication Request': medicações prescritas. Há outros recursos FHIR referentes à medicações, mas utilizaremos apenas esse, por ora;

Ressalte-se a natureza interconectividade desses recursos. Um recurso 'condition' que inclua um diagnóstico sempre referenciará o paciente diagnosticado (recurso 'Patient'), o exame que demonstrou a alteração motivadora do diagnóstico (recurso 'Observation'), por exemplo. Outros recursos, como 'Practitioner', são atrelados a pedidos de exames ou a consultas clínicas. Medicações prescritas também referenciam o paciente e o prescritor. Esse design visa abstrair o mais completamente possível a totalidade do processo clínico para o prontuário eletrônico.

Todos os dados aqui expostos são fictícios, gerados em inteligência artificial, para testes iniciais.

## Limitações:

Este módulo não está integrado com nenhum tipo de prontuário eletrônico. Ademais, ainda não há um servidor ou banco de dados dedicado à esses dados, o que limita a possibilidade de testes de sua arquitetura. Assinala-se aqui essas deficiências, também como propostas de futuras melhorias para outros testes.

## Referência:

[BRASIL. Ministério da Saúde. Secretaria de Ciência, Tecnologia, Inovação e Complexo da Saúde. Secretaria de Vigilância em Saúde e Ambiente. Protocolo Clínico e Diretrizes Terapêuticas para Manejo da Infecção pelo HIV em Adultos: Módulo 2: Coinfecções e Infecções Oportunistas. Brasília, DF: Ministério da Saúde, 2024. 135 p.](https://www.gov.br/aids/pt-br/central-de-conteudo/pcdts/PCDT_HIV_Modulo_2_2024_eletrnicoISBN.pdf)