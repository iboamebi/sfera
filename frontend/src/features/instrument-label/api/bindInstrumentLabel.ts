import type { InstrumentLabelRead } from "../model/types";
import { http } from "../../../shared/api/http";
import { mapInstrumentLabel } from "./instrumentLabelMapper";
import type { InstrumentLabelApiDto } from "./types";

export async function bindInstrumentLabel(
  labelId: string,
  instrumentId: string,
): Promise<InstrumentLabelRead> {
  const response = await http.post<InstrumentLabelApiDto>(
    `/instrument-labels/${labelId}/bind`,
    { instrument_id: instrumentId },
  );

  return mapInstrumentLabel(response.data);
}
