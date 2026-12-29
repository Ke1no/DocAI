"use client";

import { useState } from "react";
import { api, type Mode } from "@/lib/api";
import Library from "./library";
import SearchPanel from "./search-panel";
import ChatPanel from "./chat-panel";
import WorkspaceShell from "./workspace-shell";
import ResearchViews from "./research-views";
import WebPanel from "./web-panel";

export default function Workspace() {
  const [selected, setSelected] = useState<string[]>([]);
  const [mode, setMode] = useState<Mode>("dense");

  const scope = `${mode}:${selected.join(",")}`;

  return (
    <WorkspaceShell
      title="Find evidence in your PDFs"
      description="Find passages or ask for an answer you can verify in the PDF."
      library={
        <Library
          selected={selected}
          onSelect={setSelected}
          onIndex={async (id) => {
            await api(`documents/${id}/index`, {
              method: "POST",
            });
          }}
        />
      }
    >
      <ResearchViews
        controls={
          <label>
            Document retrieval mode
            <select
              value={mode}
              onChange={(event) => setMode(event.target.value as Mode)}
            >
              <option value="lexical">Keyword BM25</option>
              <option value="dense">Semantic dense</option>
              <option value="hybrid">Hybrid BM25 + dense</option>
            </select>
          </label>
        }
        search={
          <SearchPanel key={`search:${scope}`} ids={selected} mode={mode} />
        }
        answer={<ChatPanel key={`chat:${scope}`} ids={selected} mode={mode} />}
        web={<WebPanel />}
      />
    </WorkspaceShell>
  );
}
