# ABOUTME: Loads the framework registry and the prompt markdown into the database.
# ABOUTME: Markdown is seed input; once seeded the database is the runtime source of truth.

import asyncio
import pathlib
import sys

import asyncpg
import yaml

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mani.chat.framework.techniques import OFFERING
from mani.config import get_settings
from mani.db import config_tables, pool
from mani.models.rows import Prompt, SupportStyle

# Authored content, not code: markdown is the input this script loads, and once loaded the
# database is what the application reads. Kept outside the `mani` package for that reason -
# nothing in the running service ever opens these files.
CONTENT_DIR = pathlib.Path(__file__).resolve().parent.parent / "content"
PROMPTS_DIR = CONTENT_DIR / "prompts"
# Each style's own prompt, read after prompts/mani.md in every conversation in that style.
STYLE_PROMPTS_DIR = PROMPTS_DIR / "styles"
# Prompt rows no turn reads any more: switched off on every seed, kept for the calls that reference them.
RETIRED_PROMPTS = (
    "mani_base", "response_format", "style_directive", "style_supportive", "style_reflective",
    "voice", "conversation", "framework", "moments", "title_generation",
)
FRAMEWORKS_DIR = CONTENT_DIR / "frameworks"

# Only the files directly in frameworks/ are seeded. A framework moved into frameworks/paused/ is
# left out of the registry (its row is set inactive, never deleted, because threads and exercises
# refer to it) and comes back by moving the file up again.
def parse_prompt(path: pathlib.Path) -> dict:
    """Split a prompt file into its YAML frontmatter and its body."""
    raw = path.read_text()
    if not raw.startswith("---"):
        raise ValueError(f"{path.name} has no frontmatter")
    _, frontmatter, body = raw.split("---", 2)
    meta = yaml.safe_load(frontmatter) or {}
    if "name" not in meta:
        raise ValueError(f"{path.name} frontmatter has no name")
    return {
        "id": meta.get("id"),
        "name": meta["name"],
        "description": meta.get("description", ""),
        "content": body.strip(),
        "model_id": meta.get("model_id"),
        "model_parameters": meta.get("model_parameters") or {},
        "routing": meta.get("routing") or {},
    }


def parse_framework(path: pathlib.Path) -> dict:
    """Split a framework file into its YAML frontmatter (the activation and stage data) and body.

    Reuses the same frontmatter/body split as a prompt file - only the fields differ. The
    file's own `id` names the framework; the previous version wrote it by hand alongside
    two hardcoded entries.
    """
    raw = path.read_text()
    if not raw.startswith("---"):
        raise ValueError(f"{path.name} has no frontmatter")
    _, frontmatter, body = raw.split("---", 2)
    meta = yaml.safe_load(frontmatter) or {}
    for required in ("id", "name", "phases"):
        if required not in meta:
            raise ValueError(f"{path.name} frontmatter has no {required}")
    activation = meta.get("activation") or {}
    return {
        "id": meta["id"],
        "name": meta["name"],
        "summary": meta.get("summary", ""),
        "body": body.strip(),
        # No longer read for routing - admin.frameworks.activation carries that now - but
        # kept human-readable rather than blank, for anyone looking at the table directly.
        "activation_conditions": activation.get("central_indication", ""),
        "phases": meta["phases"],
        "display_order": meta.get("display_order", 0),
        "activation": activation,
        "stages": meta.get("stages") or {},
    }


def missing_for_activation(framework: dict) -> list[str]:
    """What an active framework lacks of the content a turn reads, named by its path in the file: each style's
    five steps, the worked example, and each stage's line, purpose and when it is answered. Empty when it can be seeded active,
    so a paused framework moved back fails here, not in a live chat."""
    stages = framework["stages"]
    offering = stages.get(OFFERING) or {}
    missing = [f"stages.offering.explain.{style.value}" for style in SupportStyle
               if not (offering.get("explain") or {}).get(style.value)]
    if not offering.get("example"):
        missing.append("stages.offering.example")
    for phase in framework["phases"]:
        if phase == OFFERING:
            continue
        stage = stages.get(phase) or {}
        missing += [f"stages.{phase}.{key}" for key in ("intro", "purpose", "ready_when") if not stage.get(key)]
    return missing


# What a prompt file sets; a change to any of them is a new version of the prompt.
SEEDED_PROMPT_FIELDS = ("description", "content", "model_id", "model_parameters", "routing")


async def seed_prompt(conn: asyncpg.Connection, prompt: dict, source: str) -> None:
    """A prompt file into its row. A new name is inserted at version 1; a changed one goes through the admin
    portal's own update, which keeps the version it replaces, so every reply's prompt version can be read back."""
    row = await conn.fetchrow(
        f"select {config_tables.PROMPT_COLUMNS} from admin.prompts where name = $1", prompt["name"])
    if row is None:
        await conn.execute(
            """
            insert into admin.prompts (id, name, description, content, model_id, model_parameters, routing)
            values (coalesce($1::uuid, gen_random_uuid()), $2, $3, $4, $5, $6, $7)
            """,
            prompt["id"], prompt["name"], prompt["description"], prompt["content"], prompt["model_id"],
            prompt["model_parameters"], prompt["routing"],
        )
        return
    current = Prompt.from_record(row)
    changes = {name: prompt[name] for name in SEEDED_PROMPT_FIELDS
               if (getattr(current, name) or None) != (prompt[name] or None)}
    if changes:
        await config_tables.update_prompt(conn, current.id, changes, change_summary=f"seeded from {source}")


async def seed() -> None:
    settings = get_settings()
    conn = await asyncpg.connect(settings.database_url)
    # The app's own jsonb handling, so the prompt history is written by the same code the admin portal uses.
    await pool.configure(conn)
    try:
        async with conn.transaction():
            framework_files = sorted(FRAMEWORKS_DIR.glob("*.md"))
            if not framework_files:
                raise SystemExit(f"no framework files in {FRAMEWORKS_DIR}")

            for path in framework_files:
                framework = parse_framework(path)
                missing = missing_for_activation(framework)
                if missing:
                    raise SystemExit(f"{path.name} cannot be active, it lacks: {', '.join(missing)}")
                await conn.execute(
                    """
                    insert into admin.frameworks
                        (id, name, summary, body, activation_conditions, phases,
                         display_order, activation, stages, is_active)
                    values ($1, $2, $3, $4, $5, $6, $7, $8::jsonb, $9::jsonb, true)
                    on conflict (id) do update set
                        is_active = true,
                        name = excluded.name,
                        summary = excluded.summary,
                        body = excluded.body,
                        activation_conditions = excluded.activation_conditions,
                        phases = excluded.phases,
                        display_order = excluded.display_order,
                        activation = excluded.activation,
                        stages = excluded.stages
                    """,
                    framework["id"],
                    framework["name"],
                    framework["summary"],
                    framework["body"],
                    framework["activation_conditions"],
                    framework["phases"],
                    framework["display_order"],
                    framework["activation"],
                    framework["stages"],
                )
                print(f"  {framework['name']:<28} {len(framework['stages'])} stages")
            seeded_ids = [parse_framework(path)["id"] for path in framework_files]
            paused = await conn.fetch(
                "update admin.frameworks set is_active = false "
                "where is_active and not (id = any($1::text[])) returning id",
                seeded_ids,
            )
            for row in paused:
                print(f"  {row['id']:<28} paused")
            print(f"frameworks: {len(framework_files)}")

            files = [*sorted(PROMPTS_DIR.glob("*.md")), *sorted(STYLE_PROMPTS_DIR.glob("*.md"))]
            if not files:
                raise SystemExit(f"no prompt files in {PROMPTS_DIR}")

            for path in files:
                prompt = parse_prompt(path)
                await seed_prompt(conn, prompt, path.name)
                print(f"  {prompt['name']:<18} {len(prompt['content']):>6} chars")
            print(f"prompts: {len(files)}")
            # Prompts no turn reads any more. Named rather than "every row with no file", so a prompt made in the
            # portal is never switched off.
            retired = await conn.fetch(
                "update admin.prompts set is_active = false "
                "where is_active and name = any($1::text[]) returning name",
                list(RETIRED_PROMPTS),
            )
            for row in retired:
                print(f"  {row['name']:<18} retired")
    finally:
        await conn.close()


if __name__ == "__main__":
    asyncio.run(seed())
