import { Expedition } from "@/components/Expedition";

export default function Home() {
  return (
    <>
      <noscript>
        <style>{`.intro-copy{opacity:1!important;pointer-events:auto!important;animation:none!important}.skip-intro,.loader,.tracker{display:none!important}html{scrollbar-width:thin!important}`}</style>
      </noscript>
      <Expedition />
    </>
  );
}
