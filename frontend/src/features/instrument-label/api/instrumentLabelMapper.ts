import type { InstrumentLabelRead } from "../model/types";
import type { InstrumentLabelApiDto } from "./types";

export function mapInstrumentLabel(
  dto: InstrumentLabelApiDto,
): InstrumentLabelRead {
  return {
    id: dto.id,
    labelType: dto.label_type,
    value: dto.value,
    status: dto.status,
    instrumentId: dto.instrument_id,
  };
}
