// Fiksne oznake: boje faza, lepa imena artefakata i nivoa ucenika.

export const PHASE_COLORS = ['var(--p1)', 'var(--p2)', 'var(--p3)', 'var(--p4)']

export const ARTIFACT_TITLES = {
  needs_analysis: 'Analiza potreba (oblast, studija slučaja)',
  prior_knowledge_analysis: 'Analiza predznanja',
  student_generator: 'Generisani učenici',
  existing_curricula_analysis: 'Analiza postojećih kurikuluma',
  curriculum_validation: 'Validacija kurikuluma',
  curriculum_evaluation: 'Evaluacija kurikuluma (pravila grafa)',
  learning_outcomes: 'Nastavni ishodi',
  curriculum_structure: 'Nastavni plan',
  competency_identification: 'Kompetencije',
  achievement_indicators: 'Pokazatelji ostvarenosti',
  curriculum_documentation: 'Dokumentacija kurikuluma',
  lesson_generator: 'Lekcije',
  lesson_evaluator: 'Ocena lekcije (evaluator)',
  curriculum_evaluator: 'Ocena kurikuluma (evaluator)',
  example_generator: 'Zbirka rešenih primera',
  exercise_generator: 'Zadaci',
  exercise_solver: 'Provera zadataka (rešavač)',
  material_quality_check: 'Provera kvaliteta materijala',
  formatting_export: 'Materijali (kurikulum, lekcije, zadaci)',
  teacher: 'Delovi lekcije (čas)',
  knowledge_state: 'Stanje znanja učenika',
  test_generator: 'Test',
  scope_check: 'Obuhvat',
  test_taking: 'Odgovori učenika na testu',
  answer_grader: 'Ocene',
  objective_achievement: 'Ostvarenost ishoda i stanje znanja',
  adaptive_adjustment: 'Predlog adaptacije (sledeće za učenje)',
  quality_evaluator: 'Ocena kvaliteta',
  optimizer: 'Predlozi za doradu',
  feedback_manager: 'Odluka o doradi',
  final_report: 'Završni izveštaj',
  materijali: 'Svi materijali (markdown)',
}

const LEVEL_NAMES = { beginner: 'početnik', intermediate: 'srednji', advanced: 'napredni' }

export function studentLabel(system, id) {
  if (id === 'all') return 'svi učenici'
  const s = (system?.students || []).find((x) => x.id === id)
  if (s?.params?.label) return s.params.label            // generisani ucenik: ime
  const level = s?.params?.level || id
  return LEVEL_NAMES[level] || level
}

// Kratka oznaka za krug u ucionici: "Marko Petrović" -> "MP", "početnik" -> "poč"
export function studentInitials(label) {
  const words = String(label || '').trim().split(/\s+/).filter(Boolean)
  if (words.length >= 2) return (words[0][0] + words[1][0]).toUpperCase()
  return (words[0] || '?').slice(0, 3)
}

export function levelName(level) {
  return LEVEL_NAMES[level] || level
}

export function phaseShortName(name) {
  return String(name || '').replace(/^Faza \d+ - /, '')
}
