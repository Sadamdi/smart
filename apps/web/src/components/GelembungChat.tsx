import type { ReactNode } from "react";
import { cx } from "./ui";

export function GelembungChat({ dari, children }: { dari: "pengguna" | "asisten"; children: ReactNode }) {
  const pengguna = dari === "pengguna";
  return (
    <div className={cx("flex items-start gap-2", pengguna ? "justify-end" : "justify-start")}>
      {!pengguna && (
        // eslint-disable-next-line @next/next/no-img-element
        <img src="/nyala.svg" alt="" className="mt-5 h-8 w-8 shrink-0" />
      )}
      <div className={cx("flex max-w-[85%] flex-col gap-1", pengguna ? "items-end" : "items-start")}>
      <span className="text-xs font-semibold text-muted">{pengguna ? "Kamu" : "Asisten SMART"}</span>
      <div
        className={cx(
          "rounded-kartu px-4 py-3 text-sm leading-relaxed",
          pengguna ? "whitespace-pre-wrap rounded-br-md bg-fill text-white" : "rounded-bl-md bg-c2 text-navy",
        )}
      >
        {children}
      </div>
      </div>
    </div>
  );
}
