# Guía: hacerlo en tu cuenta de AWS

Usa la región **us-east-1 (N. Virginia)** en todos los pasos.

## Antes: crea tu cuenta de AWS

Un AWS Builder ID no es una cuenta de AWS. Usa el [registro avanzado](https://signin.aws.amazon.com/signup?request_type=register), que crea la cuenta con correo y usuario raíz.

Si la página dice "you will create a new AWS account managed through your Builder ID", estás en el registro nuevo. Esa cuenta no tiene usuario raíz, sus usuarios IAM no entran a la consola y [no admite funciones entre regiones](https://docs.aws.amazon.com/accounts/latest/reference/supported-services-sign-up-new.html). Esta guía no está adaptada a ella.

Durante el registro puedes elegir entre dos planes:

- **Paid**: acepta cupones de créditos promocionales. Te pueden cobrar lo que los créditos no cubran.
- **Free**: no genera cargos, pero [no acepta otros créditos promocionales](https://docs.aws.amazon.com/awsaccountbilling/latest/aboutv2/free-tier-plans.html).

Los créditos promocionales [no cubren AWS Marketplace](https://aws.amazon.com/awscredits/), por donde se cobra Claude en Bedrock. Cuenta con pagar esa parte.

## 1. Pon una alerta de gasto

1. En la consola de AWS, busca **Budgets** y elige **Create budget**.
2. Usa la plantilla **Monthly cost budget**, con 5 USD y tu correo.

La alerta te avisa, pero no detiene el gasto. Revisa también que tu cuenta tenga un método de pago válido, porque Bedrock lo necesita para activar Claude.

## 2. Crea un usuario para trabajar

No uses el usuario raíz para el trabajo diario.

1. Busca **IAM**, entra a **Users** y elige **Create user**. Dale acceso a la consola.
2. Agrégale estos permisos:
   - `SignInLocalDevelopmentAccess`: para usar `aws login`
   - `AmazonS3FullAccess`: para crear el bucket y subir archivos
   - `AmazonBedrockFullAccess`: para usar Claude
3. Activa MFA en el usuario raíz y en el nuevo.

Cierra sesión y entra con el usuario nuevo. No necesitas crear access keys.

## 3. Instala AWS CLI e inicia sesión

En PowerShell:

```powershell
winget install -e --id Amazon.AWSCLI
```

Cierra PowerShell, ábrelo otra vez y corre:

```powershell
aws --version
aws configure set region us-east-1
aws login
aws sts get-caller-identity
```

La versión debe ser 2.32.0 o posterior. El último comando muestra tu número de cuenta: tápalo si tomas una captura.

## 4. Entrena el modelo

```powershell
git clone https://github.com/mannticora/ecosense-ai-api
cd ecosense-ai-api/ozone
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python download_data.py
python train.py
```

El resultado debe ser casi igual a la tabla del README. **Captura 1:** la terminal.

## 5. Sube los resultados a S3

El nombre del bucket debe ser único en todo AWS. Cambia `TU-NOMBRE`, solo con minúsculas, números y guiones:

```powershell
aws s3 mb s3://ozone-forecast-TU-NOMBRE-2026 --region us-east-1
python upload.py ozone-forecast-TU-NOMBRE-2026
```

**Captura 2:** la carpeta `ozone` del bucket en la consola de S3.

## 6. Pide la explicación a Claude

```powershell
python explain.py ozone-forecast-TU-NOMBRE-2026
```

**Captura 3:** la explicación y la línea de tokens.

Si sale `AccessDeniedException`, espera hasta 15 minutos y prueba otra vez: la primera llamada activa el modelo en tu cuenta.

## 7. Limpia al terminar

Cuando ya tengas las capturas:

```powershell
aws s3 rb s3://ozone-forecast-TU-NOMBRE-2026 --force
aws logout
```
