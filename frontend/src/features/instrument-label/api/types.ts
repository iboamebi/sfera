import type {
  InstrumentLabelStatus,
  InstrumentLabelType,
} from "../model/types";

export interface InstrumentLabelApiDto {
  id: string;
  label_type: InstrumentLabelType;
  value: string;
  status: InstrumentLabelStatus;
  instrument_id: string | null;
}
