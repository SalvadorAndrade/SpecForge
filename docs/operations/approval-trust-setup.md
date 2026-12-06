# Configuración única de confianza para aprobaciones

Esta guía configura la confianza una sola vez para que un Product Owner pueda firmar un alcance de sprint reutilizable. No administra claves ni ejecuta las operaciones aprobadas. El trust policy debe estar protegido por el host fuera del repositorio, y fuera de la escritura del agente y del proceso SpecForge. Si el host no puede demostrarlo, SpecForge deja el resultado en `NEEDS_REVIEW`.

## 1. Preparar la identidad de firma

El Product Owner selecciona una clave OpenSSH dedicada y protegida por passphrase, o crea una fuera del repositorio:

```sh
ssh-keygen -t ed25519 -a 64 -f ~/.ssh/specforge-approval -C "specforge approval signer"
```

La clave privada permanece con el Product Owner. No se copia al proyecto, a checkpoints, al handoff, a logs ni al agente. Solo se entrega la clave pública al administrador de confianza del host.

## 2. Registrar el ancla de confianza

Un administrador del host coloca `allowed_signers`, el trust policy JSON y, cuando se use, el Key Revocation List de OpenSSH en una ruta administrada por otra identidad. La ruta y todos sus directorios padres deben:

* quedar fuera del repositorio evaluado;
* ser archivos/directorios regulares, sin symlinks;
* no ser propiedad del UID que ejecuta SpecForge;
* no permitir escritura efectiva al proceso, grupos u otros usuarios.

`allowed_signers` utiliza el formato OpenSSH y el namespace exacto:

```text
po@example.invalid namespaces="specforge-approval-v2" ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAA... owner-key
```

Ejemplo de trust policy (usar IDs e identidades reales del proyecto; no colocar claves privadas):

```json
{
  "schema_version": "1.0.0",
  "policy_id": "host-specforge-approvals",
  "namespace": "specforge-approval-v2",
  "allowed_signers": "allowed_signers",
  "revoked_keys": "revoked.krl",
  "revoked_approval_ids": [],
  "revoked_principals": [],
  "signers": [
    {
      "principal": "po@example.invalid",
      "role": "product_owner",
      "project_ids": ["portfolio-app"],
      "repository_identities": ["https://github.com/owner/portfolio-app"]
    }
  ]
}
```

Si no existe un administrador/host capaz de mantener esta frontera, no se debe mover el trust policy a un archivo del mismo usuario y considerarlo equivalente. Las ACL se verifican de forma conservadora mediante permisos efectivos del proceso, pero SpecForge no es un administrador de políticas y no proporciona aislamiento frente al propietario/root del host.

## 3. Preparar un scope reutilizable

El Product Owner crea un payload v2 con `project_id`, identidad del repositorio, rol, ejecutor observado, sprint/tareas, operaciones rutinarias, destino/rama, presupuesto, vigencia y restricciones. `approval_id` es estable y `reuse.mode` es `reusable_scope`; para riesgo 3, use `single_operation` con un `operation_id` nuevo.

Deje `scope.subject_digest` temporalmente en 64 ceros y ejecute:

```sh
specforge approval digest --input approval-draft.json --json
```

El resultado JSON contiene `canonical_payload` con el digest material calculado. Para guardar exactamente los bytes que se firmarán, el dueño del archivo puede usar Python estándar:

```sh
specforge approval digest --input approval-draft.json --json \
  | python3 -c 'import json,sys; from pathlib import Path; r=json.load(sys.stdin); Path("approval.json").write_text(json.dumps(r["canonical_payload"], ensure_ascii=False, sort_keys=True, indent=2)+"\n", encoding="utf-8")'
```

Copie `approval.json` a `.specforge/approvals/<id>.json` usando el procedimiento explícito del proyecto. El CLI no escribe ni aprueba el payload.

## 4. Firmar una sola vez para el alcance

Desde el directorio que contiene la copia canónica del payload, el Product Owner ejecuta OpenSSH sobre ese archivo:

```sh
ssh-keygen -Y sign -f ~/.ssh/specforge-approval -n specforge-approval-v2 approval.json
```

OpenSSH crea la firma detached `approval.json.sig`; se conserva junto al registro. El verificador espera la firma en el path del registro más `.sig`.

La firma abarca el payload canónico completo. El campo `executor` local debe usar el principal observado `uid:<n>`; el verificador compara ese valor con el UID efectivo del proceso y no afirma qué agente está ejecutando. Para operaciones del repositorio GitHub se usa `github:<login>` observado por `gh api user`; esto autentica la cuenta observada para la consulta, no los scopes de escritura del token.

## 5. Reutilizar y revalidar

La solicitud de verificación debe declarar el proyecto, ejecutor, rol requerido, operación, destino, presupuesto y al menos el sprint o la tarea actual. La rama debe corresponder a la rama actual observada por Git. Ejemplo esquemático (sustituir los valores con la identidad y el scope reales):

```json
{
  "schema_version": "1.0.0",
  "project_id": "portfolio-app",
  "repository_identity": "https://github.com/owner/portfolio-app",
  "executor": "uid:<effective-uid>",
  "executor_adapter": "filesystem",
  "operation": "scope.local_implementation",
  "branch": "feature/current-sprint",
  "sprint_id": "S008",
  "task_id": "S008-01",
  "target": "repository-root",
  "budget_usd": 0,
  "required_role": "product_owner",
  "required_labels": ["activity:implementation"]
}
```

`specforge approval verify` verifica firma, rol, proyecto, repositorio, operación, delegación, scope, presupuesto, vigencia y revocación. `specforge readiness evaluate` puede recibir `--trust-policy`, `--approval-request` y `--permission-request`; vuelve a evaluar las entradas actuales. Para G2 local, la solicitud de permiso debe incluir el mismo `project_id` y `repository_identity`, adaptador `filesystem`, operación `implementation.write` o `bootstrap.apply`, y recurso exactamente `.`. G2 solo observa escritura en la raíz del proyecto evaluado. Para merge/publicación GitHub, el `resource` debe coincidir con el remoto GitHub del repositorio. No existe adaptador de despliegue; G2 `deploy` permanece `NEEDS_REVIEW`. `specforge permission inspect` solo observa permisos.

Una aprobación reutilizable cubre las operaciones y tareas firmadas durante su vigencia aunque haya commits rutinarios. Cambios de proyecto, tareas, ejecutor, operaciones, destino, presupuesto o restricciones requieren una aprobación nueva. Aprobaciones sensibles son específicas de una operación. Reintentar localmente una operación autorizada puede ser válido, pero este Core no implementa prevención global de replay entre clones, restauraciones u operaciones offline.

## Limitaciones observables

* OpenSSH `ssh-keygen -Y sign/verify` fue probado localmente con una clave sintética efímera; no se usó la clave del Product Owner ni se creó un trust root persistente.
* Un trust policy bajo el mismo UID resulta `NEEDS_REVIEW`, aunque tenga un nombre o ruta separada.
* La observación local informa un UID; no identifica el nombre de una sesión de Codex, Claude Code o ChatGPT.
* `gh api user`, rol de repositorio, permisos de rama y reglas son evidencia separada. Roles generales no prueban scopes del token ni permiso efectivo futuro.
* Estado offline, restauración de clones, reloj incorrecto, reglas cambiantes o permisos que no expone el host quedan `NEEDS_REVIEW`.
* Readiness nunca ejecuta una acción ni concede un permiso.
