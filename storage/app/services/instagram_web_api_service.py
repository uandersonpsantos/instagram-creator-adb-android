
import base64
import json
import os
import random
import re
import string
import struct
import time
import uuid
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse

import nacl.public
import pyotp
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from curl_cffi import requests


IMPERSONATE = "chrome146"
URL_INSTAGRAM = "https://www.instagram.com"
ID_APP_INSTAGRAM = "936619743392459"
ID_ASBD = "359341"
DOC_ID_LOGIN = "9807605492696448"
DOC_ID_FORM_DESKTOP = "25761199393541178"
DOC_ID_AUTH_CODE_ENTRY = "34414353874878894"
DOC_ID_AUTH_SUBMIT = "25017097917894476"
CRN_AUTH_CODE = "comet.igweb.PolarisAuthPlatformCodeEntryRoute"
QPL_LOGIN = "516759801"

DOC_ID_CAA_SUBMIT_RECAPTCHA = "25344249978604116"
DOC_ID_CAA_RESET_PASSWORD = "25366017989734603"
CRN_CAA_RESET = "comet.igweb.PolarisCAAIGAccountRecoveryResetPasswordRoute"
CRN_CAA_RESET_HOME = "comet.igweb.PolarisCAAIGAccountRecoverySearchRoute"

IMAGES_FOLDER = Path(__file__).resolve().parents[2] / "imagens"
PROFILE_TIMEOUT = 30
PHOTO_TIMEOUT = 30
MAX_PHOTO_ATTEMPTS = 2

HS_FALLBACK = "20558.HYP:instagram_web_pkg.2.1...0"
DYN_FALLBACK = (
    "7xeUmwlEnwn8K2Wmh0no6u5U4e0yoW3q32360CEbo1nEhw2nVE4W0qa0FE2awt81s8hwnU6a3a1YwBgao6C1uwoE2swlo5q4U2zxe2GewGw9a361qw8Xwn8e87q0oa2-azo7u3u2C2O0Lo6-3u2WE5B0bK1Iwqo5p0qZ6goK10xKi2K7E5y2-0-8K9x60ma1Xw6Dw"
)
CSR_FALLBACK = (
    "gVkT2Ihexkl2JHNvdPZtv9blOmB-x2db4elfKjF6uRKJqcp2Rj8YhdflGjV8G9V2Bha8xXDGh3oORfB9Nf4shxr8F9RDqAxKufxm8CCKmagHKlyrhQvwLzo9USKdxim2am6FpFZ1i78bGK4pu2uteEDwAG5aAxCl2Vu7FUWHxu789e6UnxSV82jw8i00lRiiewww2jku8g1Ko1CXz80Re1nwlFi0am8U1UU3Hw1_i1wCh8y8gLe0iV02WOwe9w6QwgXc1rwDYE9jxy1kghwNgixolgkU6Cp0Kw1ga0ZXw1A-00z78"
)
HSDP_FALLBACK = (
    "goA2Q5U4NCh4mlamgNu8CtFihLd4vyorCyV8dk786-1qw8O4N0BxHxkup0My9oeEoe02Fu02By0qB02xo1Ro0o6wf-"
)
HBLP_FALLBACK = (
    "0cG0DUjAwSw8O1qwg86m0DE4G6E4i1Ax20Doebw52wtU1xEdU4W0AE3xwrE0P-12w1n20wcw0YW1fx21-wc-0bgwc-360QU3_wbO0o-1bw4RBw4NxG0V82NwNwio"
)
SJSP_FALLBACK = "goA2Q5U4N7h4mlamgNu8CtFihLtin-9xK4F85e1LwmE2cxcg9oqUl7Cgc8ym1je"

COMMON_HEADERS = {
    "Accept-Language": "pt-BR,pt;q=0.9",
    "Upgrade-Insecure-Requests": "1",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,"
        "image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7"
    ),
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-User": "?1",
    "Sec-Fetch-Dest": "document",
    "Sec-Ch-Ua": '"Not-A.Brand";v="24", "Chromium";v="146"',
    "Sec-Ch-Ua-Mobile": "?0",
    "Sec-Ch-Ua-Platform": '"Windows"',
    "Accept-Encoding": "gzip, deflate, br",
    "Priority": "u=0, i",
    "Connection": "keep-alive",
}

_BIO_CITIES = (
    "Sao Paulo",
    "Rio de Janeiro",
    "Brasilia",
    "Salvador",
    "Fortaleza",
    "Belo Horizonte",
    "Manaus",
    "Curitiba",
    "Recife",
    "Goiania",
    "Belem",
    "Porto Alegre",
    "Sao Luis",
    "Maceio",
    "Natal",
    "Joao Pessoa",
    "Aracaju",
    "Florianopolis",
    "Vitoria",
    "Santos",
    "Campinas",
)
_BIO_PROFESSIONS = (
    "Advogada",
    "Enfermeira",
    "Contadora",
    "Medica",
    "Engenheira",
    "Programadora",
    "Professora",
    "Psicologa",
    "Arquiteta",
    "Jornalista",
    "Designer",
    "Nutricionista",
    "Dentista",
    "Vendedora",
    "Estudante",
    "Fisioterapeuta",
    "Autonoma",
)
_BIO_HOBBIES = (
    "Yoga nas horas vagas",
    "Praia nas horas vagas",
    "Leitura nas horas vagas",
    "Fotografia nas horas vagas",
    "Natacao nas horas vagas",
    "Culinaria nas horas vagas",
    "Podcasts nas horas vagas",
    "Documentarios nas horas vagas",
    "Jardinagem nas horas vagas",
    "Corrida nas horas vagas",
    "Bike nas horas vagas",
    "Cinema nas horas vagas",
)
_BIO_THEMES = (
    "yoga",
    "praia",
    "natacao",
    "leitura",
    "vinil",
    "plantas",
    "cafe",
    "corrida",
    "surf",
    "arte",
    "cinema",
    "viagens",
    "montanha",
    "series",
)
_BIO_THINGS = (
    "plantas",
    "praia",
    "cafe",
    "leitura",
    "yoga",
    "series",
    "musica ao vivo",
    "podcasts",
    "skate",
    "corrida",
    "culinaria",
    "viagens",
    "fotografia",
    "jardinagem",
    "documentarios",
)
_BIO_OPENINGS = ("Tranquila", "Simples", "Direta", "Boa energia", "Sem pressa", "Um dia de cada vez")

_graphql_counter = 0


def next_graphql_request_id():
    global _graphql_counter
    _graphql_counter += 1
    n = _graphql_counter
    s = ""
    while n > 0:
        n, r = divmod(n - 1, 26)
        s = chr(ord("a") + r) + s
    return s or "a"


def random_segment(length=6):
    alphabet = string.ascii_lowercase + string.digits
    return "".join(random.choice(alphabet) for _ in range(length))


def web_session_id():
    return random_segment() + ":" + random_segment() + ":" + random_segment()


def cookie_value_from_set_cookie(lines, name):
    prefix = name + "="
    for raw_line in lines:
        if not raw_line:
            continue
        part = raw_line.split(";", 1)[0].strip()
        if part.startswith(prefix):
            return part[len(prefix) :]
    return None


def all_cookies_from_set_cookie(lines):
    out_dict = {}
    for raw_line in lines:
        if not raw_line:
            continue
        part = raw_line.split(";", 1)[0].strip()
        if "=" in part:
            k, v = part.split("=", 1)
            out_dict[k.strip()] = v.strip()
    return out_dict


def jazoest_from_lsd(lsd):
    if lsd:
        return "2" + str(sum(ord(c) for c in lsd))
    return "22265"


def extract_lsd(html):
    m = re.search(r'\["LSD",\[\],\{"token":"([^"]+)"\}', html)
    return m.group(1) if m else None


def extract_json_field(html, key):
    m = re.search('"%s":"([^"]*)"' % re.escape(key), html)
    return m.group(1) if m else None


def graphql_state_from_html(html):
    lsd = extract_lsd(html) or ""
    rh = re.search(r'"rollout_hash":"(\d+)"', html)
    rollout = rh.group(1) if rh else ""
    hsi_m = re.search(r'"hsi":"(\d+)"', html)
    hsi = hsi_m.group(1) if hsi_m else ""
    spin_r = re.search(r'"__spin_r":(\d+)', html)
    spin_b = re.search(r'"__spin_b":"([^"]+)"', html)
    spin_t = re.search(r'"__spin_t":(\d+)', html)
    sr = spin_r.group(1) if spin_r else (rollout or "")
    web_s = extract_json_field(html, "__s") or web_session_id()
    return {
        "lsd": lsd,
        "jazoest": jazoest_from_lsd(lsd),
        "__rev": rollout or sr,
        "__hsi": hsi,
        "__spin_r": sr,
        "__spin_b": spin_b.group(1) if spin_b else "trunk",
        "__spin_t": spin_t.group(1) if spin_t else str(int(time.time())),
        "__s": web_s,
        "__dyn": extract_json_field(html, "__dyn") or DYN_FALLBACK,
        "__csr": extract_json_field(html, "__csr") or CSR_FALLBACK,
        "__hsdp": extract_json_field(html, "__hsdp") or HSDP_FALLBACK,
        "__hblp": extract_json_field(html, "__hblp") or HBLP_FALLBACK,
        "__sjsp": extract_json_field(html, "__sjsp") or SJSP_FALLBACK,
        "__hs": extract_json_field(html, "__hs") or HS_FALLBACK,
    }


def merge_relay_state(state, html):
    patch = graphql_state_from_html(html)
    for k, v in patch.items():
        if v:
            state[k] = v


def encrypt_password_for_browser(password_plain, public_key_hex, key_id, version=10):
    timestamp_sec = int(time.time())
    aes_key = os.urandom(32)
    iv_zeros = bytes([0] * 12)
    aes = AESGCM(aes_key)
    aad = str(timestamp_sec).encode("utf-8")
    ciphertext_with_tag = aes.encrypt(iv_zeros, password_plain.encode("utf-8"), aad)
    tag = ciphertext_with_tag[-16:]
    cipher_body = ciphertext_with_tag[:-16]
    pub = bytes.fromhex(public_key_hex)
    sealed_box = nacl.public.SealedBox(nacl.public.PublicKey(pub))
    encrypted_key = sealed_box.encrypt(aes_key)
    kid = int(key_id)
    binary_payload = (
        b"\x01"
        + bytes([kid])
        + struct.pack("<h", len(encrypted_key))
        + encrypted_key
        + tag
        + cipher_body
    )
    b64 = base64.b64encode(binary_payload).decode("utf-8")
    return "#PWD_BROWSER:%s:%s:%s" % (version, timestamp_sec, b64)


def extract_encryption_keys(response_json):
    block = (response_json.get("data") or {}).get("caa_password_encryption_data") or {}
    crypto_data = block.get("encryption_data") or {}
    pub = crypto_data.get("public_key")
    kid = crypto_data.get("key_id")
    if not pub or kid is None:
        raise RuntimeError("Response missing public_key / key_id for password encryption.")
    return str(pub), int(kid)


def build_cookie_header(cookies):
    order = ("ig_did", "csrftoken", "datr", "mid", "wd")
    parts = []
    seen = set()
    for name in order:
        if name in cookies and cookies[name]:
            parts.append("%s=%s" % (name, cookies[name]))
            seen.add(name)
    for k in sorted(cookies.keys()):
        if k in seen or not cookies[k]:
            continue
        parts.append("%s=%s" % (k, cookies[k]))
    return "; ".join(parts)


def cookies_from_session(session):
    jar = session.cookies
    if hasattr(jar, "get_dict"):
        d = jar.get_dict()
        if isinstance(d, dict):
            return dict(d)
    out_dict = {}
    try:
        for c in jar:
            out_dict[getattr(c, "name", "")] = getattr(c, "value", "")
    except (TypeError, AttributeError):
        try:
            for k, v in dict(jar).items():
                out_dict[str(k)] = str(v)
        except Exception:
            pass
    return {k: v for k, v in out_dict.items() if k}


def apply_set_cookie(session, lines):
    for raw_line in lines:
        if not raw_line:
            continue
        part = raw_line.split(";", 1)[0].strip()
        if "=" in part:
            name, value = part.split("=", 1)
            name, value = name.strip(), value.strip()
            try:
                session.cookies.set(name, value, domain=".instagram.com", path="/")
            except Exception:
                session.cookies.set(name, value)


def graphql_body(
    state,
    friendly_name,
    id_doc,
    variables,
    qpl_ids=None,
    analytics_tag=None,
    crn="comet.igweb.PolarisCAAIGLoginHomepageRoute",
    ccg="GOOD",
):
    form_payload = {
        "av": "0",
        "__d": "www",
        "__user": "0",
        "__a": "1",
        "__req": next_graphql_request_id(),
        "__hs": state["__hs"],
        "dpr": "1",
        "__ccg": ccg,
        "__rev": state["__rev"],
        "__s": state["__s"],
        "__hsi": state["__hsi"],
        "__dyn": state["__dyn"],
        "__csr": state["__csr"],
        "__hsdp": state["__hsdp"],
        "__hblp": state["__hblp"],
        "__sjsp": state["__sjsp"],
        "__comet_req": "7",
        "lsd": state["lsd"],
        "jazoest": state["jazoest"],
        "__spin_r": state["__spin_r"],
        "__spin_b": state["__spin_b"],
        "__spin_t": state["__spin_t"],
        "fb_api_caller_class": "RelayModern",
        "fb_api_req_friendly_name": friendly_name,
        "server_timestamps": "true",
        "variables": json.dumps(variables, separators=(",", ":")),
        "doc_id": id_doc,
    }
    if crn is not None:
        form_payload["__crn"] = crn
    if qpl_ids:
        form_payload["qpl_active_flow_ids"] = qpl_ids
    if analytics_tag:
        form_payload["fb_api_analytics_tags"] = json.dumps([analytics_tag], separators=(",", ":"))
    else:
        form_payload["fb_api_analytics_tags"] = "[]"
    return urlencode(form_payload)


def graphql_headers(session, state, friendly_name, referer):
    cookies = cookies_from_session(session)
    csrf = cookies.get("csrftoken") or ""
    return {
        "Accept": "*/*",
        "Accept-Language": "pt-BR,pt;q=0.9",
        "Content-Type": "application/x-www-form-urlencoded",
        "Origin": URL_INSTAGRAM,
        "Referer": referer,
        "Sec-Ch-Prefers-Color-Scheme": "light",
        "Sec-Ch-Ua": COMMON_HEADERS["Sec-Ch-Ua"],
        "Sec-Ch-Ua-Full-Version-List": "",
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Model": "",
        "Sec-Ch-Ua-Platform": '"Windows"',
        "Sec-Ch-Ua-Platform-Version": "",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "User-Agent": COMMON_HEADERS["User-Agent"],
        "X-Asbd-Id": ID_ASBD,
        "X-Csrftoken": csrf,
        "X-Fb-Friendly-Name": friendly_name,
        "X-Fb-Lsd": state["lsd"],
        "X-Ig-App-Id": ID_APP_INSTAGRAM,
        "X-Ig-Max-Touch-Points": "0",
        "Accept-Encoding": "gzip, deflate, br",
        "Priority": "u=1, i",
        "Cookie": build_cookie_header(cookies),
    }


def post_graphql(
    session,
    state,
    friendly_name,
    doc_id,
    variables,
    qpl_ids=None,
    analytics_tag=None,
    referer=None,
    crn="comet.igweb.PolarisCAAIGLoginHomepageRoute",
    ccg="GOOD",
):
    ref = referer if referer else URL_INSTAGRAM + "/"
    encoded_body = graphql_body(
        state,
        friendly_name,
        doc_id,
        variables,
        qpl_ids=qpl_ids,
        analytics_tag=analytics_tag,
        crn=crn,
        ccg=ccg,
    )
    r = session.post(
        URL_INSTAGRAM + "/api/graphql",
        headers=graphql_headers(session, state, friendly_name, ref),
        data=encoded_body,
        timeout=60,
    )
    apply_set_cookie(session, r.headers.get_list("set-cookie"))
    response_text = r.text
    if response_text.startswith("for (;;);"):
        response_text = response_text[9:]
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        raise RuntimeError("Invalid GraphQL response (HTTP %s): %s" % (r.status_code, response_text[:800]))


def start_instagram_session():
    waterfall_id = str(uuid.uuid4())
    session = requests.Session(impersonate=IMPERSONATE)

    r1 = session.get(
        "https://instagram.com/",
        headers=COMMON_HEADERS,
        allow_redirects=False,
        timeout=30,
    )
    lines1 = r1.headers.get_list("set-cookie")
    ig_did = cookie_value_from_set_cookie(lines1, "ig_did")
    if not ig_did:
        raise RuntimeError("ig_did missing from first response (status %s)." % r1.status_code)

    r2 = session.get(
        URL_INSTAGRAM + "/",
        headers={**COMMON_HEADERS, "Cookie": "ig_did=" + ig_did},
        timeout=30,
    )
    if r2.status_code != 200:
        raise RuntimeError("Second request failed: HTTP %s" % r2.status_code)

    lines2 = r2.headers.get_list("set-cookie")
    ck = all_cookies_from_set_cookie(lines2)
    csrftoken = ck.get("csrftoken")
    datr = ck.get("datr")
    mid = ck.get("mid")
    for name, value in (("ig_did", ig_did), ("csrftoken", csrftoken), ("datr", datr), ("mid", mid)):
        if value:
            try:
                session.cookies.set(name, value, domain=".instagram.com", path="/")
            except Exception:
                pass

    html = r2.text
    lsd = extract_lsd(html)
    if not lsd:
        raise RuntimeError("LSD token not found in HTML.")

    state = graphql_state_from_html(html)
    state["lsd"] = lsd
    state["jazoest"] = jazoest_from_lsd(lsd)

    try:
        session.cookies.set("wd", "1920x897", domain=".instagram.com", path="/")
    except Exception:
        pass

    session_data = {
        "waterfall_id": waterfall_id,
        "ig_did": ig_did,
        "csrftoken": csrftoken,
        "datr": datr,
        "mid": mid,
        "lsd": lsd,
        "jazoest": state["jazoest"],
    }
    return session, session_data, state


def fetch_encryption_keys(session, state):
    qpl = "175125627," + QPL_LOGIN
    tag = "qpl_active_flow_ids=" + qpl
    graphql_response = post_graphql(
        session,
        state,
        "CAARegistrationFormDesktopQuery",
        DOC_ID_FORM_DESKTOP,
        {"args": {}, "ig_age_data": None, "scale": 1},
        qpl_ids=qpl,
        analytics_tag=tag,
    )
    return extract_encryption_keys(graphql_response)


def build_login_variables(username, encrypted_password, ig_did, waterfall_id):
    ts = str(int(time.time()))
    guid = uuid.uuid4().hex[:16]
    event_request_id = str(uuid.uuid4())
    extra = {
        "ab_test_data": "",
        "shared_prefs_data": "",
        "cuid": "",
        "guid": guid,
        "jazoest": "",
        "lgndim": "",
        "lgnjs": ts,
        "lgnrnd": "",
        "locale": "",
        "login_source": "caa_login",
        "lsd": "",
        "next": "",
        "prefill_contact_point": "",
        "prefill_source": "",
        "prefill_type": "",
        "skstamp": "",
        "timezone": "",
    }
    return {
        "input": {
            "actor_id": "0",
            "client_mutation_id": "1",
            "access_flow_version": "pre_mt_behavior",
            "app": "instagram",
            "auth_domain_data_key": None,
            "caa_login_request_extra_info": extra,
            "credential_type": "password",
            "dyi_job_id": "",
            "enc_password": {"sensitive_string_value": encrypted_password},
            "event_request_id": event_request_id,
            "identifier": username,
            "ig_web_device_id": ig_did,
            "initial_request_id": "1",
            "lids": None,
            "login_source": "COMET_HEADERLESS_LOGIN",
            "next": None,
            "passkey_payload": None,
            "password": {"sensitive_string_value": encrypted_password},
            "persistent": True,
            "query_params": "{}",
            "trusted_device_records": "{}",
            "use_uid_to_login": False,
            "waterfall_id": waterfall_id,
        },
        "scale": 1,
    }


def redirect_uri_auth_platform(login_response):
    block = (login_response.get("data") or {}).get("caa_login_web") or {}
    uri = block.get("redirect_uri")
    if not isinstance(uri, str):
        return None
    if "auth_platform" not in uri or "apc=" not in uri:
        return None
    if uri.startswith("/"):
        return URL_INSTAGRAM + uri
    if uri.startswith("http://"):
        return "https://" + uri[len("http://") :]
    return uri


def auth_platform_get_headers():
    return {
        "Accept-Language": "pt-BR,pt;q=0.9",
        "Upgrade-Insecure-Requests": "1",
        "User-Agent": COMMON_HEADERS["User-Agent"],
        "Accept": COMMON_HEADERS["Accept"],
        "Sec-Fetch-Site": "same-origin",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Dest": "document",
        "Referer": URL_INSTAGRAM + "/",
        "Sec-Ch-Ua": COMMON_HEADERS["Sec-Ch-Ua"],
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"Windows"',
        "Sec-Ch-Ua-Platform-Version": "",
        "Sec-Ch-Ua-Model": "",
        "Sec-Ch-Ua-Full-Version-List": "",
        "Sec-Ch-Prefers-Color-Scheme": "light",
        "Accept-Encoding": "gzip, deflate, br",
        "Priority": "u=0, i",
        "Dpr": "1",
        "Viewport-Width": "1920",
    }


def extract_apc_from_url(url):
    parsed = urlparse(url)
    vals = parse_qs(parsed.query).get("apc") or []
    if vals:
        return vals[0]
    m = re.search(r"[?&]apc=([^&]+)", url)
    return m.group(1) if m else ""


def follow_auth_platform_redirect(session, redirect_uri, state):
    r = session.get(
        redirect_uri,
        headers=auth_platform_get_headers(),
        timeout=60,
        allow_redirects=True,
    )
    r.raise_for_status()
    apply_set_cookie(session, r.headers.get_list("set-cookie"))
    final_url = str(r.url)
    apc = extract_apc_from_url(final_url)
    if not apc:
        raise RuntimeError("apc parameter not found. URL: %s" % final_url[:300])
    merge_relay_state(state, r.text)
    return apc, final_url


def graphql_auth_code_entry(session, state, apc, referer):
    return post_graphql(
        session,
        state,
        "AuthPlatformCodeEntryViewQuery",
        DOC_ID_AUTH_CODE_ENTRY,
        {"apc": apc},
        qpl_ids=None,
        analytics_tag=None,
        referer=referer,
        crn=None,
        ccg="EXCELLENT",
    )


def graphql_submit_code(session, state, apc, code, referer):
    return post_graphql(
        session,
        state,
        "useAuthPlatformSubmitCodeMutation",
        DOC_ID_AUTH_SUBMIT,
        {"input": {"actor_id": "0", "client_mutation_id": "1", "code": code, "encrypted_ap_context": apc}},
        qpl_ids=None,
        analytics_tag=None,
        referer=referer,
        crn=CRN_AUTH_CODE,
        ccg="EXCELLENT",
    )


def is_auth_code_successful(payload):
    block = (payload.get("data") or {}).get("xfb_auth_platform_submit_code") or {}
    if block.get("error_message") is not None:
        return False
    if block.get("ap_error_code") is not None:
        return False
    return bool(block.get("redirect_uri"))


def is_login_successful(payload):
    block = (payload.get("data") or {}).get("caa_login_web") or {}
    if block.get("ig_authenticated") is not True:
        return False
    if block.get("error_code") is not None:
        return False
    return True


def www_claim_from_response(response):
    v = response.headers.get("x-ig-set-www-claim") or response.headers.get("X-Ig-Set-Www-Claim")
    return v.strip() if v else None


def refresh_home(session, state):
    h = {**COMMON_HEADERS, "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "navigate", "Referer": URL_INSTAGRAM + "/"}
    r = session.get(URL_INSTAGRAM + "/", headers=h, timeout=PROFILE_TIMEOUT)
    apply_set_cookie(session, r.headers.get_list("set-cookie"))
    if r.status_code == 200 and r.text:
        merge_relay_state(state, r.text)


def first_name_from_username(username):
    u = (username or "").strip()
    if not u:
        return "User"
    part = re.split(r"[._]", u, maxsplit=1)[0]
    return (part or u)[:50]


def xhr_accounts_headers(session, state, referer, www_claim):
    cookies = cookies_from_session(session)
    csrf = cookies.get("csrftoken") or ""
    return {
        "Accept": "*/*",
        "Accept-Language": "pt-BR,pt;q=0.9",
        "Sec-Fetch-Dest": "empty",
        "Sec-Fetch-Mode": "cors",
        "Sec-Fetch-Site": "same-origin",
        "Referer": referer,
        "User-Agent": COMMON_HEADERS["User-Agent"],
        "Sec-Ch-Ua": COMMON_HEADERS["Sec-Ch-Ua"],
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"Windows"',
        "X-Requested-With": "XMLHttpRequest",
        "X-Ig-App-Id": ID_APP_INSTAGRAM,
        "X-Asbd-Id": ID_ASBD,
        "X-Csrftoken": csrf,
        "X-Ig-Www-Claim": www_claim,
        "X-Instagram-Ajax": state.get("__rev", "") or "",
        "X-Web-Session-Id": state.get("__s", "") or "",
    }


def get_edit_jazoest(session, state, www_claim_ref):
    ref = URL_INSTAGRAM + "/accounts/edit/"
    h = xhr_accounts_headers(session, state, ref, www_claim_ref[0])
    r = session.get(URL_INSTAGRAM + "/api/v1/accounts/edit/web_form_data/", headers=h, timeout=PROFILE_TIMEOUT)
    wc = www_claim_from_response(r)
    if wc:
        www_claim_ref[0] = wc
    try:
        return str(r.json().get("jazoest") or "22782")
    except Exception:
        return "22782"


def post_profile_photo(session, state, image_path, www_claim_ref):
    boundary = "----WebKitFormBoundary" + uuid.uuid4().hex[:16]
    bytes_img = image_path.read_bytes()
    mime_type = "image/jpeg"
    ext = image_path.suffix.lower()
    if ext == ".png":
        mime_type = "image/png"
    elif ext == ".webp":
        mime_type = "image/webp"
    multipart_body = (
        ("--%s\r\n" % boundary)
        + ('Content-Disposition: form-data; name="profile_pic"; filename="%s"\r\n' % image_path.name)
        + ("Content-Type: %s\r\n\r\n" % mime_type)
    ).encode() + bytes_img + ("\r\n--%s--\r\n" % boundary).encode()
    ref = URL_INSTAGRAM + "/accounts/edit/"
    h = xhr_accounts_headers(session, state, ref, www_claim_ref[0])
    h.pop("X-Requested-With", None)
    h["Content-Type"] = "multipart/form-data; boundary=" + boundary
    h["Origin"] = URL_INSTAGRAM
    r = session.post(
        URL_INSTAGRAM + "/api/v1/web/accounts/web_change_profile_picture/",
        headers=h,
        data=multipart_body,
        timeout=PHOTO_TIMEOUT,
    )
    wc = www_claim_from_response(r)
    if wc:
        www_claim_ref[0] = wc
    return r


def update_biography(session, state, username, biography, jazoest, www_claim_ref):
    ref = URL_INSTAGRAM + "/accounts/edit/"
    h = xhr_accounts_headers(session, state, ref, www_claim_ref[0])
    h["Content-Type"] = "application/x-www-form-urlencoded"
    h["Origin"] = URL_INSTAGRAM
    form_fields = {
        "biography": biography,
        "chaining_enabled": "on",
        "external_url": "",
        "first_name": first_name_from_username(username),
        "username": username,
        "jazoest": jazoest,
    }
    r = session.post(
        URL_INSTAGRAM + "/api/v1/web/accounts/edit/",
        headers=h,
        data=urlencode(form_fields),
        timeout=PROFILE_TIMEOUT,
    )
    wc = www_claim_from_response(r)
    if wc:
        www_claim_ref[0] = wc
    return r


def response_indicates_checkpoint(response):
    try:
        json_body = response.json()
    except Exception:
        return False, None
    if not isinstance(json_body, dict):
        return False, None
    if json_body.get("message") == "checkpoint_required":
        return True, json_body
    return False, None


def response_indicates_suspended_account(response):
    try:
        if "suspended" in (response.text or "").lower():
            return True
    except Exception:
        pass
    try:
        j = response.json()
        if isinstance(j, dict):
            for key in ("message", "error_title", "feedback_title", "spam", "feedback_message"):
                v = j.get(key)
                if isinstance(v, str) and "suspended" in v.lower():
                    return True
    except Exception:
        pass
    return False


def profile_photo_response_ok(response):
    cp, _ = response_indicates_checkpoint(response)
    if cp:
        return False
    if not (200 <= response.status_code < 400):
        return False
    try:
        j = response.json()
        if isinstance(j, dict) and j.get("status") == "fail":
            return False
    except Exception:
        pass
    return True


def pick_random_image(folder):
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    files = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in exts]
    if not files:
        raise FileNotFoundError("Nenhuma imagem em subpastas de %s (use %s)" % (folder, exts))
    return random.choice(files)


def pick_random_image_except(folder, excluded):
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    norm = {p.resolve() for p in excluded}
    files = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in exts and p.resolve() not in norm]
    if not files:
        raise FileNotFoundError("Nenhuma outra imagem nas subpastas (ja usadas: %s)." % len(norm))
    return random.choice(files)


def generate_female_bio():
    city = random.choice(_BIO_CITIES)
    profession = random.choice(_BIO_PROFESSIONS)
    hobby = random.choice(_BIO_HOBBIES)
    theme = random.choice(_BIO_THEMES)
    thing = random.choice(_BIO_THINGS)
    thing2 = random.choice(_BIO_THINGS)
    opener = random.choice(_BIO_OPENINGS)
    n = random.randint(10, 999)
    templates = [
        "%s em %s. %s." % (profession, city, hobby),
        "Moro em %s. Apaixonada por %s." % (city, thing),
        "Moro em %s. Curto %s no tempo livre." % (city, thing2),
        "Trabalho, descanso e %s. Cidade: %s." % (theme, city),
        "Entre %s e momentos em familia." % thing,
        "Valorizo muito %s e momentos em familia." % thing,
        "Dedicada a %s e momentos em familia." % thing,
        "Curto %s e cafe." % thing,
        "%s. Amo %s e leitura." % (opener, thing),
        "%s. Um pouco de %s e cafe." % (opener, thing),
        "Estudante em %s. %s." % (city, hobby),
        "Moro em %s. Sempre em busca de %s." % (city, thing2),
        "Perfil simples. Vivendo de %s e %s." % (thing, thing2),
        "Final de semana com %s. Moro em %s." % (thing, city),
        "Apaixonada por %s e momentos em familia." % thing,
        "Nada demais. Foco em %s e descanso." % thing,
        "Sou de %s. Entre %s e cafe." % (city, thing),
        "Leve. %s, %s e tudo bem (%s)." % (thing, city, n),
    ]
    bio = random.choice(templates)
    if len(bio) > 150:
        bio = bio[:147].rstrip() + "..."
    return bio


def after_login_photo_and_bio(session, state, username):
    refresh_home(session, state)
    www_claim = ["0"]
    r0 = session.get(
        URL_INSTAGRAM + "/",
        headers={**COMMON_HEADERS, "Sec-Fetch-Site": "same-origin", "Sec-Fetch-Mode": "navigate", "Referer": URL_INSTAGRAM + "/"},
        timeout=PROFILE_TIMEOUT,
    )
    wc0 = www_claim_from_response(r0)
    if wc0:
        www_claim[0] = wc0

    try:
        jazoest_ed = get_edit_jazoest(session, state, www_claim)
    except Exception:
        jazoest_ed = "22782"

    photo_ok = False
    if IMAGES_FOLDER.is_dir():
        used_paths = set()
        photo_response = None
        for attempt in range(1, MAX_PHOTO_ATTEMPTS + 1):
            try:
                img = pick_random_image(IMAGES_FOLDER) if attempt == 1 else pick_random_image_except(IMAGES_FOLDER, used_paths)
            except FileNotFoundError:
                break
            used_paths.add(img.resolve())
            try:
                photo_response = post_profile_photo(session, state, img, www_claim)
            except Exception:
                continue
            if response_indicates_suspended_account(photo_response):
                break
            chk, _ = response_indicates_checkpoint(photo_response)
            if chk:
                break
            if profile_photo_response_ok(photo_response):
                photo_ok = True
                break

    if not photo_ok and IMAGES_FOLDER.is_dir():
        pass

    bio = generate_female_bio()
    try:
        update_biography(session, state, username, bio, jazoest_ed, www_claim)
    except Exception:
        pass

def enable_two_factor(session, jazoest, log_fn=None):
    def _log(msg):
        try:
            if callable(log_fn):
                log_fn(msg)
        except Exception:
            pass

    accounts_entry_headers = {
        "Host": "accountscenter.instagram.com",
        "User-Agent": COMMON_HEADERS["User-Agent"],
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Referer": URL_INSTAGRAM + "/",
    }

    try:
        r = session.get(
            "https://accountscenter.instagram.com/?entry_point=app_settings",
            headers=accounts_entry_headers,
            allow_redirects=True,
            timeout=30,
        )
        if r.status_code != 200 or not r.text:
            _log(f"[2FA][ACCOUNTS] GET falhou: HTTP {r.status_code} body_len={len(r.text or '')}")
            return None

        html = r.text
        m_token = re.search(r'"?token"?[\s:]+["\']([^"\']+?)["\']', html, re.IGNORECASE)
        m_actor = re.search(r'"actorID"[\s:]+["\'](\d{8,})["\']', html, re.IGNORECASE)
        if not m_token or not m_actor:
            _log("[2FA][ACCOUNTS] Nao encontrou fb_dtsg/actorID no HTML (session pode nao estar autenticada).")
            return None

        fb_dtsg = m_token.group(1)
        actor_id = m_actor.group(1)

        accounts_graphql_headers = {
            "Host": "accountscenter.instagram.com",
            "User-Agent": COMMON_HEADERS["User-Agent"],
            "Accept": "*/*",
            "Content-Type": "application/x-www-form-urlencoded",
            "Origin": "https://accountscenter.instagram.com",
            "X-Fb-Friendly-Name": "useFXSettingsTwoFactorGenerateTOTPKeyMutation",
            "X-Asbd-Id": ID_ASBD,
        }

        generate_totp_payload = {
            "av": actor_id,
            "__user": "0",
            "__a": "1",
            "__req": "s",
            "__hs": "20507.HYP:accounts_center_pkg.2.1...0",
            "dpr": "1",
            "__rev": "1033864214",
            "__comet_req": "24",
            "fb_dtsg": fb_dtsg,
            "jazoest": jazoest,
            "fb_api_caller_class": "RelayModern",
            "fb_api_req_friendly_name": "useFXSettingsTwoFactorGenerateTOTPKeyMutation",
            "variables": json.dumps(
                {
                    "input": {
                        "client_mutation_id": str(uuid.uuid4()),
                        "actor_id": actor_id,
                        "account_id": actor_id,
                        "account_type": "INSTAGRAM",
                        "device_id": "device_id_fetch_ig_did",
                        "fdid": "device_id_fetch_ig_did",
                    }
                },
                separators=(",", ":"),
            ),
            "doc_id": "9837172312995248",
        }

        totp_response = session.post(
            "https://accountscenter.instagram.com/api/graphql/",
            headers=accounts_graphql_headers,
            data=generate_totp_payload,
            timeout=60,
        )
        if totp_response.status_code != 200:
            _log(f"[2FA][GERAR] HTTP {totp_response.status_code}: {(totp_response.text or '')[:300]}")
        j = totp_response.json()
        if isinstance(j, dict) and j.get("errors"):
            _log(f"[2FA][GERAR] GraphQL errors: {str(j.get('errors'))[:500]}")
        key_text = j["data"]["xfb_two_factor_generate_totp_key"]["totp_key"]["key_text"].replace(" ", "").strip()
        if not key_text:
            _log("[2FA][GERAR] key_text vazio/ausente na resposta.")
            return None

        enable_totp_headers = dict(accounts_graphql_headers)
        enable_totp_headers["X-Fb-Friendly-Name"] = "useFXSettingsTwoFactorEnableTOTPMutation"

        enable_totp_payload = {
            "av": actor_id,
            "__user": "0",
            "__a": "1",
            "__req": "1c",
            "__hs": "20507.HYP%3Aaccounts_center_pkg.2.1...0",
            "dpr": "1",
            "__rev": "1033864214",
            "__comet_req": "24",
            "fb_dtsg": fb_dtsg,
            "jazoest": jazoest,
            "fb_api_caller_class": "RelayModern",
            "fb_api_req_friendly_name": "useFXSettingsTwoFactorEnableTOTPMutation",
            "variables": json.dumps(
                {
                    "input": {
                        "client_mutation_id": str(uuid.uuid4()),
                        "actor_id": actor_id,
                        "account_id": actor_id,
                        "account_type": "INSTAGRAM",
                        "verification_code": pyotp.TOTP(key_text).now(),
                        "device_id": "device_id_fetch_ig_did",
                        "fdid": "device_id_fetch_ig_did",
                    }
                },
                separators=(",", ":"),
            ),
            "doc_id": "29164158613231327",
        }

        enable_response = session.post(
            "https://accountscenter.instagram.com/api/graphql/",
            headers=enable_totp_headers,
            data=enable_totp_payload,
            timeout=60,
        )
        if enable_response.status_code != 200:
            _log(f"[2FA][ENABLE] HTTP {enable_response.status_code}: {(enable_response.text or '')[:300]}")
        jj = enable_response.json()
        if isinstance(jj, dict) and jj.get("errors"):
            _log(f"[2FA][ENABLE] GraphQL errors: {str(jj.get('errors'))[:500]}")
        ok = bool((jj.get("data") or {}).get("xfb_two_factor_enable_totp", {}).get("success"))
        if not ok:
            _log(
                f"[2FA][ENABLE] success=False. Resumo: {(json.dumps(jj)[:600] if isinstance(jj, dict) else str(jj)[:300])}"
            )
        return key_text if ok else None
    except Exception as exc:
        _log(f"[2FA] Excecao: {exc}")
        return None


def build_via_api(
    username,
    password_plain,
    email_code=None,
    apply_photo_bio=True,
    get_email_code_fn=None,
    log_fn=None,
    reset_email=None,
    get_password_reset_link_fn=None,
    generate_new_password_fn=None,
):
    global _graphql_counter
    _graphql_counter = 0

    session, session_data, state = start_instagram_session()
    public_key, key_id = fetch_encryption_keys(session, state)

    encrypted_password = encrypt_password_for_browser(password_plain, public_key, key_id)
    variables = build_login_variables(username, encrypted_password, session_data["ig_did"], session_data["waterfall_id"])

    def _log(msg):
        try:
            if callable(log_fn):
                log_fn(msg)
        except Exception:
            pass

    login_response = post_graphql(
        session,
        state,
        "useCDSWebLoginMutation",
        DOC_ID_LOGIN,
        variables,
        qpl_ids=QPL_LOGIN,
        analytics_tag="qpl_active_flow_ids=" + QPL_LOGIN,
    )

    if is_login_successful(login_response):
        _log("[LOGIN] is_login_successful=True")
        totp_secret = enable_two_factor(session, state.get("jazoest") or session_data.get("jazoest") or "22782", log_fn=_log)
        if totp_secret and apply_photo_bio:
            after_login_photo_and_bio(session, state, username)
        return totp_secret

    uri_auth = redirect_uri_auth_platform(login_response)
    if uri_auth is None:
        block = (login_response.get("data") or {}).get("caa_login_web") or {}
        err_code = block.get("error_code")
        _log(f"[LOGIN] is_login_successful=False e sem redirect_uri (error_code={err_code}, msg={block.get('error_message')})")

        if str(err_code) == "1348009" and ((reset_email and callable(get_password_reset_link_fn)) or callable(generate_new_password_fn)):
            try:
                _log("[RESET] Iniciando fluxo de reset de senha (senha incorreta).")

                def _new_password():
                    if callable(generate_new_password_fn):
                        return generate_new_password_fn()
                    return "".join(random.choice(string.ascii_lowercase + string.digits) for _ in range(12))

                new_password = _new_password()

                r_reset = session.get(
                    URL_INSTAGRAM + "/accounts/password/reset/",
                    headers={**COMMON_HEADERS, "Referer": URL_INSTAGRAM + "/"},
                    timeout=30,
                    allow_redirects=True,
                )
                apply_set_cookie(session, r_reset.headers.get_list("set-cookie"))
                if r_reset.status_code == 200 and r_reset.text:
                    merge_relay_state(state, r_reset.text)

                try:
                    _log("[RESET] Solicitando envio do e-mail de login/reset...")
                    post_graphql(
                        session,
                        state,
                        "useCAASubmitReCaptchaActionMutation",
                        DOC_ID_CAA_SUBMIT_RECAPTCHA,
                        {
                            "input": {
                                "actor_id": "0",
                                "client_mutation_id": "",
                                "access_flow_version": "pre_mt_behavior",
                                "captcha_persist_data": "",
                                "captcha_response": "",
                                "cipher": "",
                                "ig_search_query": "",
                                "index": 0,
                                "next_uri": None,
                                "password": {"sensitive_string_value": ""},
                                "recover_method": "0",
                                "source": "CAA_IG_INITIATE_VIEW",
                            },
                            "scale": 1,
                        },
                        qpl_ids=QPL_LOGIN,
                        analytics_tag="qpl_active_flow_ids=" + QPL_LOGIN,
                        referer=URL_INSTAGRAM + "/accounts/password/reset/",
                        crn=CRN_CAA_RESET_HOME,
                        ccg="GOOD",
                    )
                except Exception as e:
                    _log(f"[RESET] Aviso: falha ao solicitar e-mail (continuando mesmo assim): {e}")

                if not (reset_email and callable(get_password_reset_link_fn)):
                    _log("[RESET] Sem reset_email/get_password_reset_link_fn; abortando reset.")
                    return None

                _log("[RESET] Buscando link de reset no e-mail...")
                link_confirm = get_password_reset_link_fn(reset_email)
                if not link_confirm:
                    _log("[RESET] Link de reset não encontrado no e-mail.")
                    return None

                r_conf = session.get(
                    link_confirm,
                    headers={**COMMON_HEADERS, "Referer": URL_INSTAGRAM + "/accounts/password/reset/"},
                    timeout=60,
                    allow_redirects=True,
                )
                apply_set_cookie(session, r_conf.headers.get_list("set-cookie"))
                if r_conf.status_code != 200 or not r_conf.text:
                    _log(f"[RESET] GET confirm falhou: HTTP {r_conf.status_code}")
                    return None

                merge_relay_state(state, r_conf.text)
                lsd_conf = extract_lsd(r_conf.text) or state.get("lsd") or ""
                if lsd_conf:
                    state["lsd"] = lsd_conf
                    state["jazoest"] = jazoest_from_lsd(lsd_conf)

                m_cipher = re.search(r'"cipher"\s*:\s*"([^"]+)"', r_conf.text)
                cipher = m_cipher.group(1) if m_cipher else ""
                if not cipher:
                    _log("[RESET] Cipher não encontrado no HTML do confirm.")
                    return None

                try:
                    public_key2, key_id2 = fetch_encryption_keys(session, state)
                except Exception:
                    public_key2, key_id2 = public_key, key_id

                enc_pwd = encrypt_password_for_browser(new_password, public_key2, key_id2)

                _log("[RESET] Enviando mutation de reset de senha...")
                reset_response = post_graphql(
                    session,
                    state,
                    "useCAAIGResetPasswordMutation",
                    DOC_ID_CAA_RESET_PASSWORD,
                    {
                        "input": {
                            "actor_id": "0",
                            "client_mutation_id": "1",
                            "access_flow_version": "pre_mt_behavior",
                            "cipher": cipher,
                            "login_ids": {"waterfall_id": session_data.get("waterfall_id") or str(uuid.uuid4())},
                            "next": None,
                            "pwd": {"sensitive_string_value": enc_pwd},
                            "should_skip": False,
                            "stay_logged_in_on_other_devices": True,
                            "trusted_device_records": "{}",
                        },
                        "scale": 1,
                    },
                    qpl_ids=QPL_LOGIN,
                    analytics_tag="qpl_active_flow_ids=" + QPL_LOGIN,
                    referer=str(r_conf.url),
                    crn=CRN_CAA_RESET,
                    ccg="GOOD",
                )

                block_reset = (reset_response.get("data") or {}).get("caa_ar_ig_reset_password_submit") or {}
                if not block_reset.get("redirect_uri"):
                    _log(f"[RESET] Reset não retornou redirect_uri. Resumo: {json.dumps(reset_response)[:600]}")
                    return None

                _log("[RESET] Reset concluído; seguindo para ativação do 2FA.")
                password_plain = new_password

                totp_secret = enable_two_factor(session, state.get("jazoest") or session_data.get("jazoest") or "22782", log_fn=_log)
                if totp_secret and apply_photo_bio:
                    after_login_photo_and_bio(session, state, username)
                return totp_secret
            except Exception as e:
                _log(f"[RESET] Exceção no reset: {e}")
        return None

    _log("[LOGIN] Codigo por e-mail requerido (auth_platform).")
    try:
        session.cookies.set("wd", "1920x897", domain=".instagram.com", path="/")
    except Exception:
        pass

    apc, url_code = follow_auth_platform_redirect(session, uri_auth, state)
    view_response = graphql_auth_code_entry(session, state, apc, url_code)
    if view_response.get("errors"):
        _log(f"[AUTH] ViewQuery com errors: {str(view_response.get('errors'))[:500]}")
        return None

    if not email_code and callable(get_email_code_fn):
        try:
            _log("[AUTH] Enter email verification code when prompted.")
            email_code = get_email_code_fn()
        except Exception:
            email_code = None

    if not email_code:
        _log("[AUTH] Codigo de e-mail ausente (nao encontrado/nao informado).")
        return None

    submit_response = graphql_submit_code(session, state, apc, email_code, url_code)
    if not is_auth_code_successful(submit_response):
        _log(f"[AUTH] SubmitCode falhou. Resumo: {json.dumps(submit_response)[:600]}")
        return None

    totp_secret = enable_two_factor(session, state.get("jazoest") or session_data.get("jazoest") or "22782", log_fn=_log)
    if totp_secret and apply_photo_bio:
        after_login_photo_and_bio(session, state, username)
    return totp_secret

