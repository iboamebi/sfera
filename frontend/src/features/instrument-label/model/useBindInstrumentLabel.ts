import { useMutation } from "@tanstack/react-query";

import { bindInstrumentLabel } from "../api/bindInstrumentLabel";

export function useBindInstrumentLabel() {
  return useMutation({
    mutationFn: ({
      labelId,
      instrumentId,
    }: {
      labelId: string;
      instrumentId: string;
    }) => bindInstrumentLabel(labelId, instrumentId),
  });
}
