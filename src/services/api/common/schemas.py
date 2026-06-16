from pydantic import AliasGenerator, BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class CamelCaseModel(BaseModel):
    """Base schema for everything crossing the API boundary."""

    model_config = ConfigDict(
        alias_generator=AliasGenerator(
            validation_alias=to_camel,
            serialization_alias=to_camel,
        ),
        validate_by_name=True,
        validate_by_alias=True,
        from_attributes=True,
    )


class PaginationParams(CamelCaseModel):
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)


class Page[ItemT](CamelCaseModel):
    items: list[ItemT]
    total: int
    limit: int
    offset: int


def build_page[ItemT](
    items: list[ItemT],
    total: int,
    pagination: PaginationParams,
) -> Page[ItemT]:
    """Assemble a Page from items, total, and the request pagination."""
    return Page(
        items=items,
        total=total,
        limit=pagination.limit,
        offset=pagination.offset,
    )
