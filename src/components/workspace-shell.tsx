import type { ReactNode } from "react";

type Props = {
  title: string;
  description: string;
  library: ReactNode;
  children: ReactNode;
};

export default function WorkspaceShell({
  title,
  description,
  library,
  children,
}: Props) {
  return (
    <>
      <nav className="brand-bar" aria-label="Brand">
        <div className="brand-inner">
          <a className="brand-link" href="/">
            <span className="brand-icon" aria-hidden="true">
              D
            </span>
            <span>DocAI</span>
          </a>
        </div>
      </nav>

      <main className="frame">
        <header className="hero">
          <h1>{title}</h1>
          <p>{description}</p>
        </header>

        <div className="workspace">
          <aside>{library}</aside>
          <div className="workspace-content">{children}</div>
        </div>
      </main>
    </>
  );
}
