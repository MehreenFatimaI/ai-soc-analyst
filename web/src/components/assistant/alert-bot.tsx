"use client";

import { Bot, LoaderCircle, SendHorizontal } from "lucide-react";
import { useId, useState } from "react";
import { type AiModel, askModel, type ShortAnswer } from "@/lib/assistant";
import type { Alert } from "@/lib/overview";
import { StepList } from "./step-list";

const SUGGESTIONS = ["How do I fix this?", "Did the attack work?", "What should I check first?"];
const MAX_QUESTION_CHARS = 500;

interface Message {
  question: string;
  modelLabel: string;
  reply?: ShortAnswer;
  error?: string;
}

function Reply({ message }: { message: Message }) {
  return (
    <li className="space-y-3">
      <p className="ml-auto w-fit max-w-[85%] rounded-2xl rounded-br-sm bg-ocean px-4 py-2 wrap-anywhere text-white">
        {message.question}
      </p>
      <div className="w-fit max-w-full rounded-2xl rounded-tl-sm bg-mist px-4 py-3 md:max-w-[85%]">
        <p className="text-sm font-semibold text-ocean">{message.modelLabel}</p>
        {!message.reply && !message.error && (
          <p className="mt-1 flex items-center gap-2 text-slate">
            <LoaderCircle className="size-4 animate-spin" aria-hidden />
            Writing a short answer
          </p>
        )}
        {message.error && <p className="mt-1 font-medium text-danger">{message.error}</p>}
        {message.reply && (
          <>
            <p className="mt-1 wrap-anywhere">{message.reply.answer}</p>
            {message.reply.steps.length > 0 && <StepList steps={message.reply.steps} />}
          </>
        )}
      </div>
    </li>
  );
}

interface AlertBotProps {
  alert: Alert;
  models: AiModel[];
  initialModel?: string;
}

/** Short answers about one alert, from the model the user chooses for each question. */
export function AlertBot({ alert, models, initialModel }: AlertBotProps) {
  const [modelName, setModelName] = useState(initialModel ?? models[0].name);
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const titleId = useId();
  const isBusy = messages.some(({ reply, error }) => !reply && !error);

  async function ask(text: string) {
    const trimmed = text.trim();
    const model = models.find(({ name }) => name === modelName);
    if (!trimmed || !model || isBusy) return;

    const history = messages.flatMap(({ question, reply }) =>
      reply ? [{ question, answer: [reply.answer, ...reply.steps].join(" ").slice(0, 2000) }] : [],
    );
    const message: Message = { question: trimmed, modelLabel: model.label };
    setQuestion("");
    setMessages([...messages, message]);
    try {
      const reply = await askModel(model.name, alert, trimmed, history);
      setMessages([...messages, { ...message, reply }]);
    } catch (reason) {
      setMessages([...messages, { ...message, error: (reason as Error).message }]);
    }
  }

  return (
    <section aria-labelledby={titleId} className="rounded-2xl border border-rule bg-white p-4 sm:p-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <h4 id={titleId} className="flex items-center gap-2 font-semibold">
          <Bot className="size-5 text-ocean" aria-hidden />
          Ask about this alert
        </h4>
        <label className="flex items-center gap-2">
          <span className="text-slate">Answer from</span>
          <select
            value={modelName}
            onChange={(event) => setModelName(event.target.value)}
            className="h-10 rounded-lg border border-rule bg-white px-2 font-medium"
          >
            {models.map(({ name, label }) => (
              <option key={name} value={name}>
                {label}
              </option>
            ))}
          </select>
        </label>
      </div>
      <ul aria-live="polite" className="space-y-5 not-empty:mt-5">
        {messages.map((message, index) => (
          <Reply key={index} message={message} />
        ))}
      </ul>
      <div className="mt-4 flex flex-wrap gap-2">
        {SUGGESTIONS.map((suggestion) => (
          <button
            key={suggestion}
            type="button"
            disabled={isBusy}
            onClick={() => void ask(suggestion)}
            className="cursor-pointer rounded-full border border-rule px-3 py-1.5 text-sm font-medium text-ocean hover:bg-sky disabled:cursor-default disabled:opacity-60"
          >
            {suggestion}
          </button>
        ))}
      </div>
      <form
        className="mt-3 flex gap-2"
        onSubmit={(event) => {
          event.preventDefault();
          void ask(question);
        }}
      >
        <input
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          maxLength={MAX_QUESTION_CHARS}
          aria-label="Your question"
          placeholder="Type your question"
          className="h-11 min-w-0 flex-1 rounded-lg border border-rule bg-white px-3 placeholder:text-slate"
        />
        <button
          type="submit"
          aria-label="Send"
          disabled={isBusy || !question.trim()}
          className="grid size-11 shrink-0 cursor-pointer place-items-center rounded-lg bg-navy text-white hover:bg-ocean disabled:cursor-default disabled:opacity-60"
        >
          <SendHorizontal className="size-5" aria-hidden />
        </button>
      </form>
      <p className="mt-2 text-sm text-slate">AI can be wrong. Check a step before you run it.</p>
    </section>
  );
}
