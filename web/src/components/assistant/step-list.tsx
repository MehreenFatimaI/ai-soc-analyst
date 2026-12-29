export function StepList({ steps }: { steps: string[] }) {
  return (
    <ol className="mt-2 space-y-3">
      {steps.map((step, index) => (
        <li key={step} className="flex gap-3">
          <span className="grid size-6 shrink-0 place-items-center rounded-full bg-navy text-sm font-semibold text-white">
            {index + 1}
          </span>
          <span className="min-w-0 wrap-anywhere">{step}</span>
        </li>
      ))}
    </ol>
  );
}
