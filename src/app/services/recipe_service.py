import datetime
import json

from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.application.dto.pagination import PaginationDTO, PaginatedRecipesDTO, build_pagination_meta
from app.application.dto.recipe import CreateRecipeDTO, SaveRecipeDTO, UpdateRecipeDTO, RecipeFilterDTO
from app.application.mappers.recipe_mapper import RecipePublicMapper
from app.domain.exceptions import ConflictError, NotFoundError, PersistenceError, UnauthorizedError
from app.domain.models.aggregates.dataset.dataset import DatasetUpdate
from app.domain.models.aggregates.pagination.pagination import Pagination
from app.domain.models.aggregates.draft.draft import DraftUpdate
from app.domain.models.aggregates.recipe.recipe import RecipeCreate, RecipePublic, RecipeUpdate
from app.infrastructure.persistence.database import db
from app.infrastructure.persistence.repositories import UserRepository
from app.infrastructure.persistence.repositories.dataset_repository import DatasetRepository
from app.infrastructure.persistence.repositories.draft_repository import DraftRepository
from app.infrastructure.persistence.repositories.recipe_repository import RecipeRepository


class RecipeService:
    def __init__(
        self,
        recipe_repository: RecipeRepository,
        recipe_public_mapper: RecipePublicMapper,
        user_repository: UserRepository,
        draft_repository: DraftRepository,
        dataset_repository: DatasetRepository,
    ) -> None:
        self._recipe_repository = recipe_repository
        self._recipe_public_mapper = recipe_public_mapper
        self._user_repository = user_repository
        self._draft_repository = draft_repository
        self._dataset_repository = dataset_repository

    def get_all(self, filters: RecipeFilterDTO | None, pagination: PaginationDTO) -> list[RecipePublic]:
        page, per_page = pagination.page, pagination.per_page
        total_items = self._recipe_repository.count_by(filters)
        offset = (page - 1) * per_page
        recipes = self._recipe_repository.get_all(filters, Pagination(offset=offset, per_page=per_page))
        items = [self._recipe_public_mapper.map_to_public(recipe) for recipe in recipes]
        return PaginatedRecipesDTO(
            items=items,
            pagination=build_pagination_meta(page, per_page, total_items),
        )

    def create(self, recipe: CreateRecipeDTO) -> RecipePublic:
        try:
            user = self._user_repository.get_by_id(recipe.user_id)
            if user is None:
                raise NotFoundError(
                    "Usuário não encontrada",
                    code="RECIPE_AUTHOR_NOT_FOUND",
                )
            if recipe.draft_id is not None:
                draft = self._draft_repository.get_by_id(recipe.draft_id)
                if draft is None:
                    raise NotFoundError(
                        "Rascunho não encontrado.",
                        code="DRAFT_NOT_FOUND",
                    )
                if draft.author_id != recipe.user_id:
                    raise UnauthorizedError("Você não é o criador desse rascunho.", code="DRAFT_NOT_OWNED")
            recipe_to_create = RecipeCreate(
                title=recipe.title,
                description=recipe.description,
                instructions=recipe.instructions,
                ingredients=[ingredient.model_dump() for ingredient in recipe.ingredients],
                is_public=recipe.is_public,
                tags=json.dumps(recipe.tags),
                author_id=recipe.user_id,
                draft_id=recipe.draft_id,
            )
            created_recipe = self._recipe_repository.create(recipe_to_create)
            recipe = self._recipe_repository.get_by_id(created_recipe.id)
            if recipe is None:
                raise NotFoundError(
                    "Receita não encontrada.",
                    code="RECIPE_NOT_FOUND",
                )
            if created_recipe.draft_id is not None:
                self._draft_repository.update(created_recipe.draft_id, DraftUpdate(converted_at=datetime.datetime.now()))
                output_payload = {
                    "title": created_recipe.title,
                    "description": created_recipe.description,
                    "ingredients": [i.model_dump() for i in created_recipe.ingredients],
                    "instructions": created_recipe.instructions,
                    "tags": json.loads(created_recipe.tags),
                }
                output_text = json.dumps(output_payload, ensure_ascii=False)
                dataset_update = DatasetUpdate(output_text=output_text, recipe_id=recipe.id)
                self._dataset_repository.update_by_draft_id(created_recipe.draft_id, dataset_update)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ConflictError(
                "Não foi possível criar a receita.",
                code="RECIPE_CREATE_INTEGRITY_ERROR",
            ) from None
        except SQLAlchemyError:
            db.session.rollback()
            raise PersistenceError(
                "Falha ao persistir a receita.",
                code="RECIPE_CREATE_PERSISTENCE_ERROR",
            ) from None

        return self._recipe_public_mapper.map_to_public(recipe)

    def get_by_id(self, recipe_id: str) -> RecipePublic:
        recipe = self._recipe_repository.get_by_id(recipe_id)
        if recipe is None:
            raise NotFoundError(
                "Receita não encontrada.",
                code="RECIPE_NOT_FOUND",
            )
        return self._recipe_public_mapper.map_to_public(recipe)

    def update(self, recipe_id: str, user_id: str, data: UpdateRecipeDTO) -> RecipePublic:
        recipe = self._recipe_repository.get_by_id(recipe_id)
        if recipe is None:
            raise NotFoundError(
                "Receita não encontrada.",
                code="RECIPE_NOT_FOUND",
            )
        if recipe.author_id != user_id:
            raise UnauthorizedError("Você não é o criador dessa receita.", code="RECIPE_NOT_OWNED")
        try:
            recipe_to_update = RecipeUpdate(
                title=data.title,
                description=data.description,
                instructions=data.instructions,
                ingredients=[ingredient.model_dump() for ingredient in data.ingredients],
                is_public=(data.is_public if recipe.original_recipe_id is None else False),
                tags=json.dumps(data.tags),
            )
            updated_recipe = self._recipe_repository.update(recipe_id, recipe_to_update)
            if updated_recipe is None:
                db.session.rollback()
                raise NotFoundError(
                    "Receita não encontrada.",
                    code="RECIPE_NOT_FOUND_AFTER_UPDATE",
                )
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ConflictError(
                "Não foi possível atualizar a receita.",
                code="RECIPE_UPDATE_INTEGRITY_ERROR",
            ) from None
        except SQLAlchemyError:
            db.session.rollback()
            raise PersistenceError(
                "Falha ao persistir a receita.",
                code="RECIPE_UPDATE_PERSISTENCE_ERROR",
            ) from None

        return self._recipe_public_mapper.map_to_public(updated_recipe)

    def delete(self, recipe_id: str, user_id: str) -> None:
        recipe = self._recipe_repository.get_by_id(recipe_id)
        if recipe is None:
            raise NotFoundError(
                "Receita não encontrada.",
                code="RECIPE_NOT_FOUND",
            )
        if recipe.author_id != user_id:
            raise UnauthorizedError("Você não é o criador dessa receita.", code="RECIPE_NOT_OWNED")
        try:
            self._recipe_repository.nullify_original_recipe(recipe_id)
            self._recipe_repository.delete(recipe_id)
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ConflictError(
                "Não foi possível excluir a receita devido a restrições de integridade no banco.",
                code="RECIPE_DELETE_INTEGRITY_ERROR",
            ) from None
        except SQLAlchemyError:
            db.session.rollback()
            raise PersistenceError(
                "Falha ao persistir a exclusão da receita.",
                code="RECIPE_DELETE_PERSISTENCE_ERROR",
            ) from None

    def save(self, data: SaveRecipeDTO) -> RecipePublic:
        try:
            recipe = self._recipe_repository.get_by_id(data.recipe_id)
            if recipe is None:
                raise NotFoundError(
                    "Receita original não encontrada",
                    code="ORIGINAL_RECIPE_NOT_FOUND",
                )
            user = self._user_repository.get_by_id(data.user_id)
            if user is None:
                raise NotFoundError(
                    "Usuário não encontrado",
                    code="USER_NOT_FOUND",
                )
            if self._recipe_repository.author_has_fork_of_original(
                data.user_id,
                data.recipe_id,
            ):
                raise ConflictError(
                    "Você já salvou essa receita.",
                    code="RECIPE_SAVE_DUPLICATE_FORK",
                )
            recipe_to_save = RecipeCreate(
                title=recipe.title,
                description=recipe.description,
                instructions=recipe.instructions,
                ingredients=[ingredient.model_dump() for ingredient in recipe.ingredients],
                is_public=False,
                tags=recipe.tags,
                author_id=data.user_id,
                original_author_id=recipe.author_id,
                original_recipe_id=data.recipe_id,
            )
            created_recipe = self._recipe_repository.create(recipe_to_save)
            saved_recipe = self._recipe_repository.get_by_id(created_recipe.id)
            if saved_recipe is None:
                db.session.rollback()
                raise NotFoundError(
                    "Receita não encontrada.",
                    code="RECIPE_NOT_FOUND_AFTER_SAVE",
                )
            db.session.commit()
        except IntegrityError:
            db.session.rollback()
            raise ConflictError(
                "Não foi possível salvar a receita.",
                code="RECIPE_SAVE_INTEGRITY_ERROR",
            ) from None
        except SQLAlchemyError:
            db.session.rollback()
            raise PersistenceError(
                "Falha ao persistir a receita.",
                code="RECIPE_SAVE_PERSISTENCE_ERROR",
            ) from None

        return self._recipe_public_mapper.map_to_public(saved_recipe)
