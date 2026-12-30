// =====================================================================
// config.js  -  Le SEUL fichier du site que tu modifies.
// Remplace REFERENCE, la clé publique, puis (chapitre 7) les 3 UID et liens.
// NE JAMAIS y mettre la clé secrète sb_secret_...
// =====================================================================
window.CONFIG = {
  SUPABASE_URL: "https://REFERENCE.supabase.co",
  SUPABASE_ANON_KEY: "sb_publishable_COLLE_ICI_TA_CLE_PUBLIQUE",
  FORMS: {
    pm: { uid: "", url: "" },   // Petite mine et semi-mécanisé
    ex: { uid: "", url: "" },   // Exploitation
    re: { uid: "", url: "" }    // Recherche
  }
};
