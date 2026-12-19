import { Alert, Stack, Typography } from "@mui/material";
import { useParams } from "react-router";

import { EditInstrumentTypeForm } from "../../features/instrument-type/ui/EditInstrumentTypeForm";
import { useInstrumentType } from "../../features/instrument-type/model/useInstrumentType";
import { useUpdateInstrumentType } from "../../features/instrument-type/model/useUpdateInstrumentType";

export function InstrumentTypePage() {
  const { instrumentTypeId } = useParams<{ instrumentTypeId: string }>();
  const id = instrumentTypeId ?? "";
  const { data, error, isLoading } = useInstrumentType(id);
  const updateMutation = useUpdateInstrumentType(id);

  if (isLoading) return <Typography>Загрузка…</Typography>;
  if (error) return <Typography>Не удалось загрузить тип СИ.</Typography>;
  if (!data) return null;

  return (
    <Stack spacing={2} sx={{ maxWidth: 760 }}>
      {updateMutation.isSuccess && (
        <Alert severity="success">Изменения сохранены.</Alert>
      )}
      {updateMutation.isError && (
        <Alert severity="error">
          Не удалось сохранить изменения. Проверьте данные и повторите попытку.
        </Alert>
      )}
      <EditInstrumentTypeForm
        key={data.id}
        instrumentType={data}
        isPending={updateMutation.isPending}
        onSubmit={(values) => updateMutation.mutate(values)}
      />
      {data.archived && (
        <Typography color="text.secondary">Тип СИ архивирован.</Typography>
      )}
    </Stack>
  );
}
