import styles from "./cuestionario.module.css";

/** Email + preferencias + sobre ti + hogar/consentimiento. Con ?dog= se omite preferencias. */
export const QUESTIONNAIRE_TOTAL_STEPS = 4;

export function getQuestionnaireStep(
  phase: "email" | "review" | "form",
  formStep: number,
  opts?: { skipDogPrefs?: boolean }
): number | null {
  if (phase === "review") return null;
  if (phase === "email") return 1;
  const total = opts?.skipDogPrefs ? QUESTIONNAIRE_TOTAL_STEPS - 1 : QUESTIONNAIRE_TOTAL_STEPS;
  const base = opts?.skipDogPrefs ? 1 : 2;
  return Math.min(formStep + base, total);
}

export function getQuestionnaireTotalSteps(opts?: { skipDogPrefs?: boolean }): number {
  return opts?.skipDogPrefs ? QUESTIONNAIRE_TOTAL_STEPS - 1 : QUESTIONNAIRE_TOTAL_STEPS;
}

export function QuestionnaireIntro() {
  return (
    <aside className={styles.intro} aria-label="Información sobre el cuestionario">
      <p className={styles.introTitle}>¿Para qué son estas preguntas?</p>
      <div className={styles.introGrid}>
        <p>
          Solo preguntamos lo que cambia el match: tipo de perro, tu hogar y tu rutina. Con eso orientamos la
          compatibilidad con animales reales de refugios colaboradores.
        </p>
        <p>
          Utilizamos <strong>inteligencia artificial</strong>, junto con los datos del refugio, para un{" "}
          <strong>match orientativo</strong>. No sustituye la visita ni la valoración del refugio.
        </p>
        <p>
          Responde con la <strong>mayor exactitud posible</strong>: cuanto más fiel sea tu perfil, más útiles serán las
          recomendaciones.
        </p>
      </div>
    </aside>
  );
}

export function StepProgress({ current, total }: { current: number; total: number }) {
  const pct = Math.round((current / total) * 100);
  return (
    <div className={styles.progress} role="status" aria-live="polite" aria-label={`Paso ${current} de ${total}`}>
      <div className={styles.progressMeta}>
        <span>
          Paso {current}/{total}
        </span>
        <span style={{ fontWeight: 500, color: "var(--muted)", fontSize: "0.82rem" }}>{pct}%</span>
      </div>
      <div className={styles.progressTrack} aria-hidden>
        <div className={styles.progressFill} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

const STEP_HINTS: Record<number, string> = {
  1: "Identificación — usamos tu email para recuperar tu perfil si ya lo completaste.",
  2: "Qué tipo de perro buscas: tamaño y energía (edad y raza son opcionales).",
  3: "Datos de contacto para que el refugio pueda localizarte.",
  4: "Hogar, convivencia, rutina y consentimiento de contacto.",
};

export function StepHint({ step }: { step: number }) {
  const hint = STEP_HINTS[step];
  if (!hint) return null;
  return <p className={styles.stepHint}>{hint}</p>;
}
