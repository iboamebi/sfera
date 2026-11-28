import type { InstrumentLabelRead } from "../model/types";
import { http } from "../../../shared/api/http";
import { mapInstrumentLabel } from "./instrumentLabelMapper";
import type { InstrumentLabelApiDto } from "./types";

export async function getInstrumentLabelByValue(
  value: string,
): Promise<InstrumentLabelRead> {
  const response = await http.get<InstrumentLabelApiDto>(
    `/instrument-labels/by-value/${encodeURIComponent(value)}`,
  );

  return mapInstrumentLabel(response.data);
}
