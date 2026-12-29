"use client";

import { useState, type ReactNode } from "react";

type Props = {
  search: ReactNode;
  answer: ReactNode;
  web: ReactNode;
  controls?: ReactNode;
};

export default function ResearchViews({
  search,
  answer,
  web,
  controls,
}: Props) {
  const [view, setView] = useState<"search" | "answer" | "web">("search");

  return (
    <>
      <div className="controls">
        <div className="switch" role="group" aria-label="Research view">
          <button
            type="button"
            aria-pressed={view === "search"}
            onClick={() => setView("search")}
          >
            Search passages
          </button>

          <button
            type="button"
            aria-pressed={view === "answer"}
            onClick={() => setView("answer")}
          >
            Ask the agent
          </button>

          <button
            type="button"
            aria-pressed={view === "web"}
            onClick={() => setView("web")}
          >
            MCP web search
          </button>
        </div>

        {view !== "web" && controls}
      </div>

      <div hidden={view !== "search"}>{search}</div>
      <div hidden={view !== "answer"}>{answer}</div>
      <div hidden={view !== "web"}>{web}</div>
    </>
  );
}
