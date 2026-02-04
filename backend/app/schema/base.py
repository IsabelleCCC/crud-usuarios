from pydantic import BaseModel, ConfigDict


class AppBaseModel(BaseModel):
	model_config = ConfigDict(
		from_attributes=True,
		alias_generator=None,
		populate_by_name=True
	)
