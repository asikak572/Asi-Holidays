import { createContext, useContext, useEffect, useState } from "react";
import { getSite } from "./api";

const DEFAULTS = {
  whatsapp_number: import.meta.env.VITE_WHATSAPP_NUMBER || "",
  phone_display: "",
  email: "",
  address: "",
  opening_hours: "",
  response_time: "2 working hours",
  about_text: "ASI Global Travel plans personal holidays and tours for individuals, couples, families and groups, across India and abroad.",
  mission: "Make holiday planning simple, personal and trustworthy for every traveller.",
  vision: "To be the travel partner families and friends trust first, known for honest quotes, personal care and journeys that feel effortless from the first message to the trip home.",
};

const Ctx = createContext(DEFAULTS);
export const useSite = () => useContext(Ctx);

export function SiteProvider({ children }) {
  const [site, setSite] = useState(DEFAULTS);
  useEffect(() => {
    getSite()
      .then((d) => setSite({ ...DEFAULTS, ...Object.fromEntries(Object.entries(d).filter(([, v]) => v !== "")) }))
      .catch(() => {});
  }, []);
  return <Ctx.Provider value={site}>{children}</Ctx.Provider>;
}
