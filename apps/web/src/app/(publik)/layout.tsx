import { Suspense } from "react";
import { KakiPortal, KepalaPortal } from "@/components/Portal";

// Datanya dimuat di peramban, jadi perpindahan halaman tidak menunggu server.
export const instant = false;

export default function LayoutPortal({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-dvh flex-col">
      <Suspense>
        <KepalaPortal />
      </Suspense>
      <main className="flex-1">
        <Suspense>{children}</Suspense>
      </main>
      <KakiPortal />
    </div>
  );
}
