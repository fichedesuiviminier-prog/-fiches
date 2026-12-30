"""Tests automatiques du site. Ils utilisent le mode démonstration :
rien n'est lu ni écrit dans la vraie base, Internet est coupé pour les pages."""
import functools, http.server, os, sys, threading, traceback
from playwright.sync_api import sync_playwright, expect

RACINE = os.path.dirname(os.path.abspath(__file__))

class Muet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

serveur = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Muet, directory=RACINE))
threading.Thread(target=serveur.serve_forever, daemon=True).start()
BASE = 'http://127.0.0.1:%d/' % serveur.server_address[1]

TESTS = []
def test(nom):
    def poser(f):
        TESTS.append((nom, f))
        return f
    return poser

def manager(p, ancre='#demo'):
    p.goto(BASE + 'gestionnaire.html' + ancre)

@test("Accueil : les 3 fiches s'ouvrent seulement avec un code")
def t1(p):
    p.goto(BASE + 'index.html')
    for i in range(3):
        expect(p.locator('#b%d' % i)).to_have_attribute('aria-disabled', 'true')
    p.fill('#code', 'AB12CD34')
    for i in range(3):
        expect(p.locator('#b%d' % i)).to_have_attribute('aria-disabled', 'false')
        assert 'kobotoolbox' in p.locator('#b%d' % i).get_attribute('href'), "lien Kobo absent"
        assert 'AB12CD34' in p.locator('#b%d' % i).get_attribute('href'), "le code n'est pas dans le lien"

@test("Accueil : le code est gardé, et le lien #c= le remplit")
def t2(p):
    p.goto(BASE + 'index.html')
    p.fill('#code', 'AB12CD34')
    p.reload()
    expect(p.locator('#code')).to_have_value('AB12CD34')
    p.goto('about:blank')
    p.goto(BASE + 'index.html#c=ZZ99YY88')
    expect(p.locator('#code')).to_have_value('ZZ99YY88')

@test("Gestionnaire : liste des fiches et recherche par référence")
def t3(p):
    manager(p)
    lignes = p.locator('#tb tr.link')
    expect(lignes).to_have_count(4)
    reference = lignes.first.locator('small').inner_text()
    p.fill('#fx', reference)
    expect(lignes).to_have_count(1)
    p.fill('#fx', 'zzz-introuvable')
    expect(lignes).to_have_count(0)

@test("Gestionnaire : ouvrir une fiche")
def t4(p):
    manager(p)
    p.locator('#tb tr.link').first.click()
    expect(p.locator('#stc')).to_be_visible()

@test("Gestionnaire : tableau de bord")
def t5(p):
    manager(p)
    expect(p.locator('#tbr')).to_contain_text('4 fiche(s)')
    p.click('#tbc summary')
    expect(p.locator('#tbd .tuile')).to_have_count(4)
    expect(p.locator('#tbd .col')).to_have_count(12)

@test("Gestionnaire : suivi des envois")
def t6(p):
    manager(p)
    p.click('#sv')
    expect(p.locator('#sb table').first).to_be_visible()

@test("Gestionnaire : code de la société, WhatsApp et QR code présents")
def t7(p):
    manager(p)
    expect(p.locator('#cd')).not_to_be_empty()
    expect(p.locator('#wa')).to_be_visible()
    expect(p.locator('#qr')).to_be_visible()

@test("Administration : la page s'affiche avec son menu")
def t8(p):
    manager(p, '#demo-admin')
    expect(p.get_by_role('navigation', name='Menu administrateur')).to_be_visible()
    expect(p.get_by_role('button', name='Toutes les fiches')).to_be_visible()

@test("Téléphone : aucune page ne déborde en largeur")
def t9(p):
    p.set_viewport_size({'width': 390, 'height': 800})
    for adresse, repere in [('index.html', '#code'), ('gestionnaire.html#demo', '#tb tr.link')]:
        p.goto(BASE + adresse)
        expect(p.locator(repere).first).to_be_visible()
        largeur = p.evaluate('document.documentElement.scrollWidth')
        assert largeur <= 390, '%s déborde : %d px' % (adresse, largeur)

@test("Aide et mode sombre sur les deux pages")
def t10(p):
    for adresse, bouton, theme in [('index.html', '#aide', '#theme'), ('gestionnaire.html#demo', '#hlp', '#thm')]:
        p.goto(BASE + adresse)
        p.click(bouton)
        expect(p.locator('dialog[open]')).to_be_visible()
        p.locator('dialog[open] button').click()
        expect(p.locator('dialog[open]')).to_have_count(0)
        avant = p.evaluate('getComputedStyle(document.body).backgroundColor')
        p.click(theme)
        assert p.evaluate('getComputedStyle(document.body).backgroundColor') != avant, 'le thème ne change pas'
        p.click(theme)

@test("Gestionnaire : imprimer une fiche")
def t11(p):
    p.add_init_script('window.print = () => { window.imprime = (window.imprime || 0) + 1 }')
    manager(p)
    p.locator('#tb tr.link').first.click()
    p.click('#pdf')
    p.wait_for_function('window.imprime === 1')
    expect(p.locator('#impr h1')).to_have_count(1)

@test("Gestionnaire : détail et export du tableau de bord")
def t12(p):
    manager(p)
    p.click('#tbc summary')
    p.locator('[data-tu=ret]').click()
    expect(p.locator('#tbdet')).to_contain_text('Sites en retard')
    p.select_option('#tba', '2026')
    expect(p.locator('#tbd .col')).to_have_count(12)
    expect(p.locator('#tbx')).to_be_visible()

@test("Gestionnaire : historique d'un statut")
def t13(p):
    manager(p)
    p.locator('#tb tr.link').first.click()
    p.click('#stc [data-k=verifiee]')
    expect(p.locator('#hst')).to_contain_text('Historique (1)')

@test("Administration : tableau de bord de toutes les sociétés")
def t14(p):
    manager(p, '#demo-admin')
    p.get_by_role('button', name='Tableau de bord').click()
    expect(p.locator('#tbg .tuile')).to_have_count(4)
    expect(p.locator('#tbg tbody tr')).to_have_count(2)

def main():
    echecs = 0
    with sync_playwright() as pw:
        nav = pw.chromium.launch()
        for nom, f in TESTS:
            ctx = nav.new_context(service_workers='block')
            ctx.route(lambda u: not u.startswith(BASE), lambda r: r.abort())
            page = ctx.new_page()
            page.set_default_timeout(10000)
            erreurs = []
            page.on('pageerror', lambda e: erreurs.append(str(e)))
            try:
                f(page)
                assert not erreurs, 'erreur dans la page : ' + erreurs[0]
                print('OK     ', nom)
            except Exception:
                echecs += 1
                print('ÉCHEC  ', nom)
                traceback.print_exc(limit=2)
            ctx.close()
        nav.close()
    serveur.shutdown()
    print('\n%d test(s), %d échec(s)' % (len(TESTS), echecs))
    sys.exit(1 if echecs else 0)

main()
