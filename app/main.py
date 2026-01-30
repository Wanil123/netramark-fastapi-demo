import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import HTMLResponse

from app.api.v1.router import api_v1_router
from app.config import settings
from app.core.database import engine
from app.middleware.request_logging import RequestLoggingMiddleware
from app.models.base import Base

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("netramark")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # auto-create tables for dev — in prod you'd rely on alembic migrations
    log.info("Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="NetraMark Biomedical API",
    description="Clinical trial patient & biomarker analysis API",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(RequestLoggingMiddleware)
app.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
async def landing_page():
    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NetraMark Biomedical API</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            min-height: 100vh;
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
        }
        .container { max-width: 760px; padding: 2rem; text-align: center; display: flex; flex-direction: column; align-items: center; }
        .lang-switch {
            display: flex; gap: 0.4rem;
            background: #1e293b; border: 1px solid #6366f1;
            border-radius: 8px; padding: 0.3rem;
            box-shadow: 0 2px 12px rgba(99,102,241,0.25);
            margin-bottom: 1.5rem; align-self: flex-end;
        }
        .lang-btn {
            background: none; border: none; color: #cbd5e1;
            padding: 0.4rem 0.85rem; border-radius: 6px;
            cursor: pointer; font-size: 0.85rem; font-weight: 600;
            transition: all 0.2s; letter-spacing: 0.03em;
        }
        .lang-btn.active { background: #6366f1; color: white; }
        .lang-btn:hover:not(.active) { color: white; background: #334155; }
        .badge {
            display: inline-block;
            background: linear-gradient(135deg, #6366f1, #8b5cf6);
            color: white; padding: 0.35rem 1rem; border-radius: 999px;
            font-size: 0.8rem; font-weight: 600;
            letter-spacing: 0.05em; text-transform: uppercase;
            margin-bottom: 1.5rem;
        }
        h1 {
            font-size: 2.5rem; font-weight: 700;
            background: linear-gradient(135deg, #60a5fa, #a78bfa);
            -webkit-background-clip: text; -webkit-text-fill-color: transparent;
            background-clip: text; margin-bottom: 1rem;
        }
        .subtitle {
            font-size: 1.1rem; color: #94a3b8;
            line-height: 1.6; margin-bottom: 2.5rem;
        }
        .cards {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem; margin-bottom: 2.5rem;
        }
        .card {
            background: #1e293b; border: 1px solid #334155;
            border-radius: 12px; padding: 1.25rem; text-align: left;
            transition: border-color 0.2s, transform 0.2s;
        }
        .card:hover { border-color: #6366f1; transform: translateY(-2px); }
        .card h3 { font-size: 0.95rem; color: #f1f5f9; margin-bottom: 0.5rem; }
        .card p { font-size: 0.82rem; color: #64748b; line-height: 1.4; }
        .card .icon { font-size: 1.5rem; margin-bottom: 0.75rem; }
        .links { display: flex; gap: 1rem; justify-content: center; flex-wrap: wrap; }
        .btn {
            display: inline-flex; align-items: center; gap: 0.5rem;
            padding: 0.75rem 1.5rem; border-radius: 8px;
            font-size: 0.95rem; font-weight: 500;
            text-decoration: none; transition: all 0.2s;
        }
        .btn-primary { background: linear-gradient(135deg, #6366f1, #8b5cf6); color: white; }
        .btn-primary:hover { opacity: 0.9; transform: translateY(-1px); }
        .btn-secondary { background: #1e293b; color: #e2e8f0; border: 1px solid #334155; }
        .btn-secondary:hover { border-color: #6366f1; }
        .tech {
            margin-top: 3rem; display: flex; gap: 0.75rem;
            justify-content: center; flex-wrap: wrap;
        }
        .tech span {
            background: #1e293b; border: 1px solid #334155;
            padding: 0.3rem 0.8rem; border-radius: 6px;
            font-size: 0.78rem; color: #94a3b8;
        }
        .footer { margin-top: 3rem; font-size: 0.8rem; color: #475569; }
    </style>
</head>
<body>
    <div class="container">
        <div class="lang-switch">
            <button class="lang-btn" onclick="setLang('en')" id="btn-en">EN</button>
            <button class="lang-btn" onclick="setLang('fr')" id="btn-fr">FR</button>
        </div>
        <div class="badge">v1.0.0</div>
        <h1>NetraMark Biomedical API</h1>
        <p class="subtitle" id="subtitle"></p>

        <div class="cards">
            <div class="card">
                <div class="icon">&#x1f9ec;</div>
                <h3 data-en="Patients" data-fr="Patients">Patients</h3>
                <p id="card-patients"></p>
            </div>
            <div class="card">
                <div class="icon">&#x1f9ea;</div>
                <h3 data-en="Biomarkers" data-fr="Biomarqueurs">Biomarkers</h3>
                <p id="card-biomarkers"></p>
            </div>
            <div class="card">
                <div class="icon">&#x1f4ca;</div>
                <h3 data-en="Analyses" data-fr="Analyses">Analyses</h3>
                <p id="card-analyses"></p>
            </div>
            <div class="card">
                <div class="icon">&#x1f4c8;</div>
                <h3 data-en="Statistics" data-fr="Statistiques">Statistics</h3>
                <p id="card-stats"></p>
            </div>
        </div>

        <div class="links">
            <a href="/docs" class="btn btn-primary">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14,2 14,8 20,8"/><line x1="16" y1="13" x2="8" y2="13"/><line x1="16" y1="17" x2="8" y2="17"/></svg>
                Swagger UI
            </a>
            <a href="/redoc" class="btn btn-secondary">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M2 3h6a4 4 0 014 4v14a3 3 0 00-3-3H2z"/><path d="M22 3h-6a4 4 0 00-4 4v14a3 3 0 013-3h7z"/></svg>
                ReDoc
            </a>
            <a href="/health" class="btn btn-secondary">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>
                Health
            </a>
        </div>

        <div class="tech">
            <span>FastAPI</span>
            <span>SQLAlchemy 2.0</span>
            <span>Pydantic v2</span>
            <span>Alembic</span>
            <span>pytest</span>
            <span>JWT Auth</span>
        </div>

        <p class="footer" id="footer"></p>
    </div>

    <script>
    const i18n = {
        en: {
            subtitle: "REST API for clinical trial data management &mdash; patients, biomarkers, and lab analyses with automated abnormality detection.",
            patients: "CRUD with diagnosis, treatment groups, enrollment tracking and soft-delete.",
            biomarkers: "Define biomarker panels with normal ranges (CRP, BDNF, IL-6...)",
            analyses: "Record lab results per visit with auto abnormal flagging.",
            stats: "Aggregate biomarker stats across treatment arms for cohort comparison.",
            footer: "Built for clinical trial data workflows"
        },
        fr: {
            subtitle: "API REST pour la gestion de donn&eacute;es d&rsquo;essais cliniques &mdash; patients, biomarqueurs et analyses de laboratoire avec d&eacute;tection automatique des anomalies.",
            patients: "CRUD avec diagnostic, groupes de traitement, suivi d&rsquo;inclusion et suppression douce.",
            biomarkers: "D&eacute;finir des panels de biomarqueurs avec plages normales (CRP, BDNF, IL-6...)",
            analyses: "Enregistrer les r&eacute;sultats labo par visite avec signalement automatique des anomalies.",
            stats: "Stats agr&eacute;g&eacute;es par biomarqueur et bras de traitement pour comparaison de cohortes.",
            footer: "Con&ccedil;u pour les workflows d&rsquo;essais cliniques"
        }
    };

    function setLang(lang) {
        localStorage.setItem("netramark_lang", lang);
        applyLang(lang);
    }

    function applyLang(lang) {
        const t = i18n[lang];
        document.getElementById("subtitle").innerHTML = t.subtitle;
        document.getElementById("card-patients").innerHTML = t.patients;
        document.getElementById("card-biomarkers").innerHTML = t.biomarkers;
        document.getElementById("card-analyses").innerHTML = t.analyses;
        document.getElementById("card-stats").innerHTML = t.stats;
        document.getElementById("footer").innerHTML = t.footer;

        // update card titles
        document.querySelectorAll("[data-" + lang + "]").forEach(function(el) {
            el.textContent = el.getAttribute("data-" + lang);
        });

        // toggle active button
        document.getElementById("btn-en").classList.toggle("active", lang === "en");
        document.getElementById("btn-fr").classList.toggle("active", lang === "fr");

        document.documentElement.lang = lang;
    }

    // detect language: saved preference > browser language > default english
    (function() {
        // v1.1: clear old cache from before i18n was added
        var version = localStorage.getItem("netramark_i18n_ver");
        if (version !== "2") {
            localStorage.removeItem("netramark_lang");
            localStorage.setItem("netramark_i18n_ver", "2");
        }

        var saved = localStorage.getItem("netramark_lang");
        if (saved && i18n[saved]) { applyLang(saved); return; }

        var browserLang = (navigator.language || navigator.userLanguage || "en").toLowerCase();
        var lang = browserLang.startsWith("fr") ? "fr" : "en";
        applyLang(lang);
    })();
    </script>
</body>
</html>"""


@app.get("/health", tags=["Health"])
async def health_check():
    return {"status": "ok"}
