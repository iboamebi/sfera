import type { InstrumentLabelRead } from "../model/types";
import { http } from "../../../shared/api/http";
import { mapInstrumentLabel } from "./instrumentLabelMapper";
import type { InstrumentLabelApiDto } from "./types";

export async function issueInstrumentLabelBatch(
  count: number,
): Promise<InstrumentLabelRead[]> {
  const response = await http.post<InstrumentLabelApiDto[]>(
    "/instrument-labels/batch",
    { count },
  );

  return response.data.map(mapInstrumentLabel);
}
